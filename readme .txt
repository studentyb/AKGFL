Environment  
```bash
conda activate py310
```
Project root  
```
/mnt/data/xzc/LLM_FL_Lang/code
```

The pipeline follows the method described in the paper:

1. **step0_new.py**  
   - Collects failing test cases and their coverage files  
   - Intersects covered methods to extract target method names  
   - Outputs: source code of failing tests + source code of target methods → fed to the LLM  
   - LLM-generated test cases are saved to `tmp/ut.json`

2. **step8_runUT2.py**  
   - Compiles the generated test cases and checks whether they pass  
   - Compilation results are written to `tmp/processed_prediction.jsonl`

3. **./clear.sh**  
   - Re-clones/resets the buggy project to avoid cumulative modifications

4. **step9_ut2Java2.py**  
   - Filters out compilable tests and appends them to the original test files according to their `className`

5. **./step10_recover.sh**  
   - Re-compiles the project (now with added tests) and collects spectrum data for SBFL

6. **./step11_renameAndMove.sh**  
   - Renames and moves the final result files to the designated directory

-------------------------------------------------------------------------------------
All steps above are automated in `main_Lang.sh`; `main_Lang2.sh` and `main_Lang3.sh` are used to run the experiments in batches.

Parameter meanings:  
`-p` project name  
`-v` version number  
`-r` experimental round index