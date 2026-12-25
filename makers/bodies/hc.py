from bake import *

def comps(h):
    o=HO[h]; I=o['map'][o['I']]; N=len(o['P']); g=coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),(N,N)); return connected_components(g,False)
for h in ['toigo_blunt_bob_with_bangs','toigo_blunt_bob','toigo_curled_under_bob_with_bangs','long01','culturalibre_hair_01','elvs_reverse_french_braid_bun','elvs_double_mh_braid','braid01']:
    k,l=comps(h); o=HO[h]; print(h,k)
    for i in np.argsort(-np.bincount(l))[:9]: q=o['P'][l==i]; print('  ',i,len(q),q.mean(0).round(2),q.min(0).round(2),q.max(0).round(2))
