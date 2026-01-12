#!/usr/bin/env python3

import os

def run_test(file_path):
    print(f'\n=== Testing {file_path} ===')
    output_path = file_path[:-4] + '.ll'
    cmd = f'python3 compiler.py {file_path} -o {output_path}'
    print(f'Running: {cmd}')
    result = os.system(cmd)
    if result == 0:
        print(f'Success! Generated: {output_path}')
    else:
        print(f'Failed with error code: {result}')

def main():
    test_files = [
        'tests/test_loop_fusion_direct.cpp',
        'tests/test_loop_invariant.cpp',
        'tests/test_loop_unrolling.cpp'
    ]
    
    for file in test_files:
        run_test(file)

if __name__ == '__main__':
    main()
