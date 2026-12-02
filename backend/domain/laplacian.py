import numpy as np

from core.errors import DomainError


def spectrum(count, edges):
    edge_matrix=np.zeros((count,count),dtype=float)
    scale=np.median([e["stride"] for e in edges])
    for row in edges:
        a,b=row["vertex_a"],row["vertex_b"]
        if b>=count:
            raise DomainError(409,"Outline refers to a missing vertex index")
        weight=float(scale/row["stride"])
        edge_matrix[a,b]=edge_matrix[b,a]=weight
    degree=edge_matrix.sum(axis=1)
    if (degree<=0).any():
        raise DomainError(409,"Outline graph has an isolated vertex")
    inverse=np.diag(1/np.sqrt(degree))
    values=np.linalg.eigvalsh(np.identity(count)-inverse@edge_matrix@inverse)
    if sum(values < 1e-7)>1:
        raise DomainError(409,"Outline graph has disconnected parts")
    return np.pad(values[1:],(0,10-count)),degree
