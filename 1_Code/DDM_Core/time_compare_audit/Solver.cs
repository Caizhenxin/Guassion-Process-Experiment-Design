using System;
using System.IO;
// Unit diffusion. Interior cell masses, absorbing boundaries. Rannacher start.
// Binary stdin: cell count, spatial intervals, dt; each cell v,a,z,T,rho,tau, count, then (decision time,side=-1 for survival).
class Solver {
 static double[] p=new double[1024],c=new double[1024],b=new double[1024];
 static double[] outp=new double[4096];
 static void Main(){
 var r=new BinaryReader(Console.OpenStandardInput());var w=new BinaryWriter(Console.OpenStandardOutput());
 while(true){
 int cells;try{cells=r.ReadInt32();}catch(EndOfStreamException){return;}
 int n=r.ReadInt32();double dt=r.ReadDouble();
 for(int g=0;g<cells;g++){
 double v=r.ReadDouble(),a=r.ReadDouble(),z=r.ReadDouble(),T=r.ReadDouble(),rho=r.ReadDouble(),tau=r.ReadDouble();
 int count=r.ReadInt32();
 double h=a/n, q=.5/(h*h),x=z/h;
 Array.Clear(p,0,n+1);
 int k=(int)x;double f=x-k;
 if(k>=2 && k<n-1){p[k-1]=(1-f)*(1-f)*(1-f)/6;p[k]=(4-6*f*f+3*f*f*f)/6;p[k+1]=(1+3*f+3*f*f-3*f*f*f)/6;p[k+2]=f*f*f/6;}
 double time=0,oldU=0,oldL=0,oldS=1,U=0,L=0,S=1,prev=0;
 int steps=0;
 double after=v*rho*(tau<=0?1:1-Math.Exp(-T/tau));
 for(int j=0;j<count;j++){
 double t=r.ReadDouble();int side=r.ReadInt32();
 while(time<t){
 bool pre=time<T;
 double step=pre?Math.Min(dt,T-time):dt;
 bool start=steps<4;
 if(start)step=Math.Min(step,dt*.25);
 double u=pre?(tau<=0?v:v*(1-Math.Exp(-(time+.5*step)/tau))):after;
 double l=q-u/(2*h),rr=q+u/(2*h);
 double A=step*(start?1:.5),B=step-A,diag=1+2*A*q,mid=1-2*B*q;
 for(int i=1;i<n;i++){
 double d=1/(diag-A*rr*c[i-1]);
 c[i]=A*l*d;
 b[i]=(mid*p[i]+B*(rr*p[i-1]+l*p[i+1])+A*rr*b[i-1])*d;
 }
 oldU=U;oldL=L;oldS=S;S=0;
 for(int i=n-1;i>=1;i--){p[i]=b[i]+c[i]*p[i+1];S+=p[i];}
 prev=time;time+=step;if(pre && T-time<1e-13)time=T;
 U=rr*p[n-1];L=l*p[1];steps++;
 }
 double frac=(t-prev)/(time-prev);
 double val=side<0?oldS+(S-oldS)*frac:(side==1?oldU+(U-oldU)*frac:oldL+(L-oldL)*frac);
 outp[j]=(t<=0 || k<2 || k>=n-1 || Math.Max(Math.Abs(v),Math.Abs(after))*h>=1)?-1:val;
 }
 for(int j=0;j<count;j++)w.Write(outp[j]);
 }w.Flush();
 }
 }
}

