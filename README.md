# Evaluation based on skexgen

## Generate NPZ files
```python step2ply.py --input path/to/step/files --output /path/to/output/directory```

## Get Test set groung truth pointcloud for deepcad
Download [test_eval](https://drive.google.com/file/d/1R_Tzourk3XDIDUsnTn_UJVq3uVWe5s38/view?usp=sharing) and unzip it 
under the data folder. This contains the point clouds from DeepCAD test set. 

## Run test
```python eval.py --real path/to/gt/pointclouds --fake path/to/generated/ply/files```

Additional arguments:

--n_exp : number of times to repeat the experiment(default 5)

--num : sample size(default 4000)

