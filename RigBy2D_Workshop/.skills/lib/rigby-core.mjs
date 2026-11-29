// Load Rigby2D's own modules so the skills can use the editor's real code
// instead of reimplementing it.
//
// Rigby2D is not a dependency of these skills — it is a checkout on disk that
// is located at run time:
//
//   1. the --rigby argument
//   2. the RIGBY2D_HOME environment variable
//   3. the nearest ancestor directory containing tools/rigby2d
//
// What comes back is the editor's own implementation of everything the rigging
// pipeline needs: the mesh generator, the distance-based auto-weighter, the
// bone model with its re-parenting and reference remapping, the pose
// evaluator, the project reader/writer and the PSD layer reader.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

export function resolveRigby(explicit) {
  if (explicit) return path.resolve(explicit);
  if (process.env.RIGBY2D_HOME) return path.resolve(process.env.RIGBY2D_HOME);

  let dir = process.cwd();
  for (let i = 0; i < 8; i++) {
    const candidate = path.join(dir, 'tools', 'rigby2d');
    if (fs.existsSync(path.join(candidate, 'package.json'))) return candidate;
    const parent = path.dirname(dir);
    if (parent === dir) break;
    dir = parent;
  }
  throw new Error('no Rigby2D checkout found: pass --rigby <path> or set RIGBY2D_HOME');
}

async function imp(rigby, rel) {
  const file = path.join(rigby, ...rel.split('/'));
  if (!fs.existsSync(file)) throw new Error(`not found in the Rigby2D checkout: ${file}`);
  return import(pathToFileURL(file).href);
}

/**
 * Loads the Rigby2D modules the pipeline uses.
 * Returns { rigby, toAffine, transform, makeBone, loadProject, workfileBytes,
 *           Pose, generateMesh, autoWeights, normalizeWeights, triangulateMesh,
 *           renameSlotRefs, renameBoneRefs, decodePng, readPsd, writePsd }.
 */
export async function loadRigby(explicit) {
  const rigby = resolveRigby(explicit);

  const math = await imp(rigby, 'src/core/math.js');
  const model = await imp(rigby, 'src/core/model.js');
  const meshgen = await imp(rigby, 'src/core/meshgen.js');
  const meshgeom = await imp(rigby, 'src/core/meshgeom.js');
  const pose = await imp(rigby, 'src/core/pose.js');
  const tools = await imp(rigby, 'src/mcp/tools.js');
  const project = await imp(rigby, 'src/cli/project.js');
  const constraintdata = await imp(rigby, 'src/core/constraintdata.js');
  const png = await imp(rigby, 'src/mcp/png.js');

  let agpsd = {};
  try {
    const ag = await imp(rigby, 'node_modules/ag-psd/dist/index.js');
    // Node has no canvas: layers are read as plain pixel data.
    ag.initializeCanvas(
      () => { throw new Error('this PSD needs a canvas to decode'); },
      (width, height) => ({ width, height, data: new Uint8ClampedArray(width * height * 4) }),
    );
    agpsd = { readPsd: ag.readPsd, writePsd: ag.writePsd };
  } catch {
    // ag-psd is only needed for PSD work; the rest works without it.
  }

  return {
    rigby,
    toAffine: math.toAffine,
    transform: math.transform,
    Affine: math.Affine,
    makeBone: model.makeBone,
    Skeleton: model.Skeleton,
    loadProject: tools.loadProject,
    workfileBytes: project.workfileBytes,
    Pose: pose.Pose,
    generateMesh: meshgen.generateMesh,
    MESH_DEFAULTS: meshgen.MESH_DEFAULTS,
    autoWeights: meshgeom.autoWeights,
    normalizeWeights: meshgeom.normalizeWeights,
    triangulateMesh: meshgeom.triangulateMesh,
    weightsAt: meshgeom.weightsAt,
    renameSlotRefs: constraintdata.renameSlotRefs,
    renameBoneRefs: constraintdata.renameBoneRefs,
    decodePng: png.decodePng,
    ...agpsd,
  };
}
