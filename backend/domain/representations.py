import numpy as np

from domain import laplacian,pieces


def embed(conn,block):
    edges=pieces.edges(conn,block["code"])
    eigen,degree=laplacian.spectrum(block["node_count"],edges)
    span=np.array([item["stride"] for item in edges])
    ratio=np.std(span)/np.mean(span)
    degree_spread=np.std(degree)/np.mean(degree)
    return np.r_[eigen, ratio*3, degree_spread*3, len(edges)/3]
