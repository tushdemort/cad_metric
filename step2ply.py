import glob
import os
import trimesh
from trimesh.sample import sample_surface
from plyfile import PlyData, PlyElement
import numpy as np
from tqdm import tqdm
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('--input',type = str,help="directory for input step file")
parser.add_argument('--output',type = str,help="output directory")
args = parser.parse_args()



inpdir = args.input
outdir = args.output

if not os.path.exists(outdir):
    os.makedirs(outdir)

N_POINTS = 2000


def write_ply(points, filename, text=False):
    """ input: Nx3, write points to filename as PLY format. """
    points = [(points[i,0], points[i,1], points[i,2]) for i in range(points.shape[0])]
    vertex = np.array(points, dtype=[('x', 'f4'), ('y', 'f4'),('z', 'f4')])
    el = PlyElement.describe(vertex, 'vertex', comments=['vertices'])
    with open(filename, mode='wb') as f:
        PlyData([el], text=text).write(f)


step_files = glob.glob(os.path.join(inpdir, '**', '*.step'), recursive=True)
# print(step_files[0])

for i in tqdm(step_files,total=len(step_files)):
    try:
        save_dir = f'hnc_ply/{i.split("\\")[1]}'
        save_path = f'{save_dir}/{i.split("\\")[-1].split('.')[0]}.ply'
        
        os.makedirs(save_dir,exist_ok=True)
        out_mesh = trimesh.load(f'{i}')
        # print(save_path)
        # Convert Scene to Trimesh
        if isinstance(out_mesh, trimesh.Scene):
            out_mesh = trimesh.util.concatenate(out_mesh.dump())

        out_pc, _ = sample_surface(out_mesh, N_POINTS)
        # save_path = i.split('hnc')[0]+"hnc_ply"+i.split('hnc')[-1].split('.')[0]+'.ply' #outdir +'/'+ i.split('hnc')[-1].split('.')[0] + '.ply'
        write_ply(out_pc,save_path)
        
        # print('done')
        
        # out_mesh = trimesh.load(f'{i}')

        # # Convert Scene to Trimesh
        # if isinstance(out_mesh, trimesh.Scene):
        #     out_mesh = trimesh.util.concatenate(out_mesh.dump())

        # out_pc, _ = sample_surface(out_mesh, N_POINTS)
        # save_path = outdir +'/'+ i.split('\\')[-1].split('.')[0] + '.ply'
        # write_ply(out_pc,save_path)
    except:
        print(i)
