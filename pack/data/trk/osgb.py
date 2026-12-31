# WGS84 lat/lon -> British National Grid (about 3 m accuracy, Helmert)
import math
def en(lat,lon):
    r=math.radians; a,b=6378137.0,6356752.3142; f,l=r(lat),r(lon); e=1-b*b/a/a; n=a/math.sqrt(1-e*math.sin(f)**2)
    x,y,z=n*math.cos(f)*math.cos(l),n*math.cos(f)*math.sin(l),n*(1-e)*math.sin(f)
    s=1+20.4894e-6; q=math.pi/648000; rx,ry,rz=-.1502*q,-.2470*q,-.8421*q
    x,y,z=-446.448+s*x-rz*y+ry*z,125.157+rz*x+s*y-rx*z,-542.060-ry*x+rx*y+s*z
    a,b=6377563.396,6356256.909; e=1-b*b/a/a; p=math.hypot(x,y); f=math.atan2(z,p*(1-e))
    for _ in range(8): n=a/math.sqrt(1-e*math.sin(f)**2); f=math.atan2(z+e*n*math.sin(f),p)
    l=math.atan2(y,x); F0=.9996012717; f0,l0=r(49),r(-2); N0,E0=-100000,400000; m=(a-b)/(a+b); S,C,T=math.sin(f),math.cos(f),math.tan(f)
    nu=a*F0/math.sqrt(1-e*S*S); rho=a*F0*(1-e)/(1-e*S*S)**1.5; h=nu/rho-1; d,u=f-f0,f+f0
    M=b*F0*((1+m+1.25*m*m+1.25*m**3)*d-(3*m+3*m*m+2.625*m**3)*math.sin(d)*math.cos(u)+(1.875*m*m+1.875*m**3)*math.sin(2*d)*math.cos(2*u)-35/24*m**3*math.sin(3*d)*math.cos(3*u))
    D=l-l0; I=M+N0; II=nu/2*S*C; III=nu/24*S*C**3*(5-T*T+9*h); A=nu/720*S*C**5*(61-58*T*T+T**4)
    IV=nu*C; V=nu/6*C**3*(nu/rho-T*T); VI=nu/120*C**5*(5-18*T*T+T**4+14*h-58*T*T*h)
    return E0+IV*D+V*D**3+VI*D**5,I+II*D*D+III*D**4+A*D**6
