import sys, pickle; from pack import pack
d, out = sys.argv[1:3]; A = {}; M = {}
for n in ['common', 'lochin', 'bori', 'arslon', 'chavandoz', 'safar', 'furgon']:
    a, m = pickle.load(open(f'{d}/{n}.pkl', 'rb')); M[n] = m
    for k, v in a.items(): A[n + '.' + k] = v
pack(out, A, M)
