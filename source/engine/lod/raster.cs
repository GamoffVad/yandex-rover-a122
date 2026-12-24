using System;
using System.IO;
public static class Raster {
    const int S=4096;
    static int[] tex=new int[S*S];
    static long over=0,used=0;
    static bool In(double val,double x,double y) {
        return val>0 || (val==0 && (y>0 || (y==0 && x<0)));
    }
    static void Paint(double ax,double ay,double bx,double by,double cx,double cy,int key) {
        int l=(int)Math.Ceiling(Math.Min(ax,Math.Min(bx,cx))-.5);
        int r=(int)Math.Floor(Math.Max(ax,Math.Max(bx,cx))-.5);
        int b=(int)Math.Ceiling(Math.Min(ay,Math.Min(by,cy))-.5);
        int t=(int)Math.Floor(Math.Max(ay,Math.Max(by,cy))-.5);
        double x0=bx-ax,y0=by-ay,x1=cx-bx,y1=cy-by,x2=ax-cx,y2=ay-cy;
        if(l<0 || r>=S || b<0 || t>=S || x0*(cy-ay)-y0*(cx-ax)<=0)throw new InvalidDataException("outside atlas or flipped quad "+key);
        for(int j=b;j<=t;j++) {
            double e=(j+.5-ay)*x0, f=(j+.5-by)*x1, g=(j+.5-cy)*x2;
            int k=(S-1-j)*S+l;
            for(int i=l;i<=r;i++,k++) {
                if(!In(e-(i+.5-ax)*y0,x0,y0))continue;
                if(!In(f-(i+.5-bx)*y1,x1,y1))continue;
                if(!In(g-(i+.5-cx)*y2,x2,y2))continue;
                if(tex[k]!=0){
                    if(over<12)Console.WriteLine("UV overlap in faces {0}, {1} at {2}, {3}", Math.Abs(key)-1,Math.Abs(tex[k])-1,i,j);
                    over++;
                }
                else used++;
                tex[k]=key;
            }
        }
    }
    public static void Main(){
        float[] p=new float[8];int id=0;
        using(var rd=new BinaryReader(File.OpenRead("lod/uv.f32"))){
            while(rd.BaseStream.Position<rd.BaseStream.Length){
                for(int k=0;k<8;k++)p[k]=rd.ReadSingle()*S;
                id++;
                Paint(p[0],p[1],p[2],p[3],p[4],p[5],id);
                Paint(p[0],p[1],p[4],p[5],p[6],p[7],-id);
            }
        }
        Console.WriteLine("{0} quads, {1} texels, {2} overlaps",id,used,over);
        using(var stream=File.Create("lod/uvmap.i32")){
            byte[] line=new byte[4*S];
            for(int j=0;j<S;j++){
                Buffer.BlockCopy(tex,j*4*S,line,0,line.Length);
                stream.Write(line,0,line.Length);
            }
        }
    }
}
