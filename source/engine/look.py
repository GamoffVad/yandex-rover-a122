from pathlib import Path
import numpy as np
import os,json,sys
# artist palette: albedo (sRGB), roughness, metallic, microfinish, coat factor, emissive intensity.
palette={
'Liner red':('c82014',.392,.016,'mold',.1,0),
'Seal red':('86160d',.54,.0,'rubber',.027,0),
'Porcelain ABS':('eceef1',.305,.025,'mold',.2,0),
'Porcelain shadow':('9da5ae',.44,.0,'mold',.14,0),
'Warm white':('e2e4e6',.345,.025,'mold',.13,0),
'Basalt ABS':('222327',.39,.022,'mold',.11,0),
'Powder coat':('1e1f22',.346,.21,'mold',.12,0),
'Graphite satin':('41444a',.287,.475,'metal',.1,0),
'Hub':('292a2d',.347,.13,'mold',.14,0),
'Wordmark':('17191c',.35,.007,'ink',.07,0),
'Signal red':('ed3323',.312,.022,'ink',.16,0),
'EPDM':('161820',.56,0,'rubber',.015,0),
'Shadow':('08090b',.71,0,None,0,0),
'Grille':('292c30',.395,.35,'metal',.02,0),
'Carbon':('25272b',.4,.15,'metal',.08,0),
'Track':('181b20',.39,0,None,0,0),
'Titanium':('949ba4',.28,.88,'metal',.12,0),
'Brushed aluminium':('c9ccce',.228,.86,'metal',.17,0),
'Tire':('202024',.664,.0,'rubber',0,0),
'Tread':('29292b',.719,.0,'rubber',0,0),
'Sidewall':('242428',.615,.0,'rubber',0,0),
'Obsidian glass':('101014',.205,.15,None,.44,0),
'Blue optics':('143560',.146,.5,None,.51,0),
'Lidar window':('073553',.092,.61,None,.54,0),
'Optic rim':('264459',.213,.7,None,.19,0),
'Pupil':('080b15',.092,.14,None,.52,0),
'Lens coating':('331e31',.151,.58,None,.6,0),
'Quartz':('a4a8b4',.256,.43,None,.32,0),
'IR emitter':('e0d9cd',.24,.15,None,.2,.29),
'Glint':('b8d7ff',.114,.64,None,.13,.35),
'Running light':('e0f3ff',.219,.0,None,.25,5.7),
'Frost edge':('93bbd7',.23,.27,None,.27,.68),
'Clear seam':('475360',.243,.38,None,.45,0),
'Light guide':('85b8d5',.29,0,None,.27,.63),
'LED dots':('b3e4ff',.3,0,None,.2,1.9),
'Stop lamp':('ff0603',.21,0,None,.27,1.45),
'Beacon':('e70400',.293,.0,None,.15,.035),
'Flag light':('f60f03',.29,.0,None,.2,.29)
}
def rgb(hexcode):return np.array(list(bytes.fromhex(hexcode)),'f')
def maps():
    import cv2
    Path('maps').mkdir(exist_ok=True)
    for i,typ in enumerate(['mold','metal','rubber']):
        sz=2048
        rng=np.random.default_rng(4110+i)
        def noise(n,m=0):
            x=rng.standard_normal((m or n,n),dtype='f')
            if n==sz and not m:return x
            return cv2.resize(x,(sz,sz),interpolation=cv2.INTER_CUBIC)
        low=noise(13)*.38+noise(37)*.28+noise(132)*.28+noise(255)*.31
        if typ=='mold':
            grain=.41*noise(680)+.27*noise(1456)+.19*noise(sz)
            grain=np.tanh(grain*1.35)
            wear=low*.38+grain*.32+noise(44,211)*.11
        if typ=='metal':
            grain=noise(40,1950)*.35+noise(288,1986)*.27+noise(sz)*.22
            wear=low*.42+grain*.24+noise(174,1000)*.19
        if typ=='rubber':
            grain=noise(264)*.23+noise(694)*.43+noise(1720)*.33+noise(sz)*.28
            wear=low*.46+grain*.23+noise(784)*.12
        # Faint rubbed pin lines, fragmented abrasion and pore noise at different scales.
        lines=np.zeros((sz,sz),np.uint8)
        for q in range([1150,2010,1950][i]):
            a,b=rng.integers(0,sz,2);theta=rng.uniform(-1.4,1.4)*[.9,.13,1.8][i];l=int(rng.lognormal(3.12,.88))
            cv2.line(lines,(int(a),int(b)),(int(a+l*np.cos(theta)),int(b+l*np.sin(theta))),int(rng.integers(27,217)),1,cv2.LINE_AA)
        wear+=lines.astype('f')*.0039
        grain-=lines.astype('f')*.0031
        dirt=np.clip(low*.24+.34*noise(142)+.28*grain,0,2.0)+np.clip(noise(sz)-2.4,0,3)*.65
        res=np.stack([128+grain*74,128+wear*92,56+94*dirt],2)
        cv2.imwrite(f'maps/{typ}_surface.png',np.clip(res,0,255).astype('uint8'),[cv2.IMWRITE_PNG_COMPRESSION,6])
        print(typ,flush=True)
if __name__=='__main__':maps()
