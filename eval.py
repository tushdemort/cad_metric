import argparse
import numpy as np
import random
import glob
import os
from multiprocessing import Pool
from plyfile import PlyData
from tqdm import tqdm
from utils.eval_cad import jsd_between_point_cloud_sets, compute_cov_mmd
import torch

def read_ply(path):
    with open(path, 'rb') as f:
        plydata = PlyData.read(f)
        x = np.array(plydata['vertex']['x'])
        y = np.array(plydata['vertex']['y'])
        z = np.array(plydata['vertex']['z'])
        vertex = np.stack([x, y, z], axis=1)
    return vertex


def downsample_pc(points, n):
    sample_idx = random.sample(list(range(points.shape[0])), n)
    return points[sample_idx]

def normalize_pc(points):
    scale = np.max(np.abs(points))
    points = points / scale
    return points


N_POINTS=2000
def collect_pc(ply):
    pc=read_ply(ply)
    if pc.shape[0]>N_POINTS:
        pc = downsample_pc(pc, N_POINTS)
    pc = normalize_pc(pc)
    return pc

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--multi',type = int, default = 1,help="does the method make multiple versions of cad")
    parser.add_argument('--num',type = int, default = 400,help="number of models to sample")
    parser.add_argument('--real',type = str,help="ground truth directory")
    parser.add_argument('--fake',type = str,help="generated cad directory")
    parser.add_argument('--n_exp',type = int,default=5,help='number of times to repeat experiment')
    args = parser.parse_args()
    outputFile = 'cad_results.txt'

    NUM_TRHEADS=12
    #Load gt pc files
    # args.real='test_eval'
    ply_files = glob.glob(os.path.join(args.real, '**', '*.ply'), recursive=True)
    load_iter = Pool(NUM_TRHEADS).imap(collect_pc, ply_files)
    gt_pc = []
    for pc in tqdm(load_iter, total=len(ply_files)):
        if len(pc) > 0:
            gt_pc.append(pc)
    gt_pcs = np.stack(gt_pc, axis=0)
    print("real point clouds: {}".format(gt_pcs.shape))


    #Load fake pc files
    # args.fake='deepcad/deepcad/ply'
    ply_files = glob.glob(os.path.join(args.fake, '**', '*.ply'), recursive=True)
    load_iter = Pool(NUM_TRHEADS).imap(collect_pc, ply_files)
    fake_pc = []
    for pc in tqdm(load_iter, total=len(ply_files)):
        if len(pc) > 0:
            fake_pc.append(pc)
    fake_pcs = np.stack(gt_pc, axis=0)
    print("fake point clouds: {}".format(fake_pcs.shape))


    fp = open(outputFile,"w")
    result_list=[]

    for i in range(args.n_exp):
        result={}
        print(f'Iteration {i}')

        # select random gt pcs
        select_idx = random.sample(list(range(len(gt_pcs))),args.num)
        rand_gt_pcs = gt_pcs[select_idx]

        select_idx = random.sample(list(range(len(fake_pcs))),args.num*args.multi)
        rand_fake_pcs = fake_pcs[select_idx]

        jsd = jsd_between_point_cloud_sets(rand_gt_pcs,rand_fake_pcs,in_unit_sphere=False)
        with torch.no_grad():
            rand_gt_pcs = torch.tensor(rand_gt_pcs).cuda()
            rand_fake_pcs = torch.tensor(rand_fake_pcs).cuda()
            result = compute_cov_mmd(rand_gt_pcs, rand_fake_pcs, batch_size=64)
        result.update({'JSD':jsd})
        print(result,file=fp)
        result_list.append(result)
    avg_result = {}
    for k in result_list[0].keys():
        avg_result.update({"avg-" + k: np.mean([x[k] for x in result_list])})
    print("average result:")
    print(avg_result)
    print(avg_result, file=fp)
    fp.close



if __name__ == '__main__':
    main()