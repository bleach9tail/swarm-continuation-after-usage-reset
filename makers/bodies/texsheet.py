from PIL import Image; import os
A='../src/A/textures/'; L='female_casualsuit01 female_casualsuit02 female_elegantsuit01 female_sportsuit01 male_casualsuit01 male_casualsuit02 male_casualsuit03 male_casualsuit05 male_casualsuit06 male_elegantsuit01 male_worksuit01 mindfront_kimono toigo_bodice_dress_with_lace_ruffle_skirt toigo_dress_with_tiered_skirt toigo_female_double-breasted_suit toigo_male_double-breasted_suit toigo_suit_with_dinner_jacket toigo_halter_dress_midi toigo_halter_dress_with_fluted_skirt toigo_strapless_ruffle_top_dress wdg_mycenaean_tunic aethelraed_flapper_dress'.split()
S=150; im=Image.new('RGB',(S*11,S*6),'#888')
for i,n in enumerate(L):
    for j,v in enumerate(('','_dye','_solid')):
        f=[A+'outfit_'+n+v+e for e in('.png','.jpg') if os.path.exists(A+'outfit_'+n+v+e)]
        if f: t=Image.open(f[0]); print(n+v,t.size,t.mode) if j==1 else 0; t=t.convert('RGBA').resize((S,S)); im.paste(t,(i%11*S,(i//11*3+j)*S),t)
im.save('tex.png')
