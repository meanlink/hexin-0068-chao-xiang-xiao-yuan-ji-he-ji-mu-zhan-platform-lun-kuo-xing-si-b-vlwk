from sklearn.neighbors import NearestNeighbors


def rank(anchor, codes, vectors):
    estimator=NearestNeighbors(metric="cosine",algorithm="brute",n_neighbors=len(codes)).fit(vectors)
    distances,indices=estimator.kneighbors([anchor])
    return [(codes[i],round(max(0,min(1,1-float(d))),6)) for d,i in zip(distances[0],indices[0],strict=True)]
