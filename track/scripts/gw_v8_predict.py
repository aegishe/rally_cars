import numpy as np
from sklearn.linear_model import LinearRegression
data = [
    [1063, 1720, 389.1, 0, 1, 0, 0, 'AMG ONE'],
    [700,  1440, 403.3, 0, 0, 0, 0, '911 GT2 RS Manthey'],
    [525,  1450, 405.4, 0, 0, 0, 0, '911 GT3 RS Manthey 992.2'],
    [730,  1637, 408.0, 0, 0, 0, 0, 'AMG GT Black Series'],
    [525,  1480, 409.3, 0, 0, 0, 0, '911 GT3 RS 992'],
    [510,  1473, 410.9, 0, 0, 0, 0, '911 GT3 Manthey 992.2'],
    [800,  1600, 412.1, 0, 0, 0, 0, 'Mustang GTD'],
    [510,  1456, 416.3, 0, 0, 0, 0, '911 GT3 992'],
    [887,  1671, 417.0, 0, 1, 0, 0, '918 Spyder'],
    [830,  1621, 418.7, 0, 1, 0, 0, 'Ferrari 296 GTB'],
    [3019, 2480, 419.2, 1, 0, 0, 0, '仰望 U9'],
    [720,  1476, 420.0, 0, 0, 0, 0, 'Ferrari 488 Pista'],
    [654,  1542, 421.3, 0, 0, 0, 0, 'Viper ACR'],
    [500,  1445, 423.1, 0, 0, 0, 0, '718 GT4 RS Manthey'],
    [650,  1650, 423.9, 0, 0, 0, 0, '911 Turbo S 992'],
    [1914, 2150, 425.3, 1, 0, 0, 0, 'Rimac Nevera'],
    [720,  1429, 428.0, 0, 0, 0, 0, 'McLaren 720S'],
    [500,  1449, 429.3, 0, 0, 0, 0, '718 GT4 RS'],
    [770,  1718, 405.0, 0, 0, 0, 0, 'Aventador SVJ'],
    [551,  1619, 438.1, 0, 0, 0, 1, 'M4 CSL'],
    [600,  1801, 443.2, 0, 0, 0, 1, 'XE SV Project 8'],
    [530,  1694, 445.5, 0, 0, 0, 1, 'M2 CS'],
    [551,  1760, 448.8, 0, 0, 0, 1, 'M3 CS'],
    [635,  1848, 449.6, 0, 0, 0, 1, 'M5 CS'],
    [550,  1844, 449.5, 0, 0, 0, 1, 'M3 CS Touring'],
    [400,  1611, 453.1, 0, 0, 0, 1, 'RS 3'],
    [330,  1429, 464.9, 0, 0, 0, 1, 'Civic Type R'],
    [325,  1401, 464.5, 0, 0, 0, 1, 'Golf GTI Ed.50'],
    [333,  1524, 473.2, 0, 0, 0, 1, 'Golf R 20 Years'],
    [843,  2370, 448.0, 0, 1, 0, 1, 'GT63 S E Performance'],
    [1093, 2250, 415.5, 1, 0, 0, 1, 'Taycan GT Manthey'],
    [1548, 2360, 424.9, 1, 0, 0, 1, 'SU7 Ultra'],
    [1093, 2250, 427.6, 1, 0, 0, 1, 'Taycan GT Weissach'],
    [1020, 2190, 455.6, 1, 0, 0, 1, 'Model S Plaid'],
    [1020, 2190, 445.2, 1, 0, 0, 1, 'Model S Plaid TP'],
    [650,  2231, 455.4, 1, 0, 0, 1, 'Ioniq 6 N'],
    [1548, 1900, 406.9, 1, 0, 0, 1, 'SU7 Ultra 原型'],
    [1003, 2460, 442.8, 1, 0, 1, 0, 'YU7 GT Track Pkg'],
    [640,  2290, 456.7, 0, 0, 1, 0, 'RS Q8 Performance'],
    [640,  2247, 458.9, 0, 0, 1, 0, 'Cayenne Turbo GT'],
    [600,  2270, 462.3, 0, 0, 1, 0, 'RS Q8'],
    [510,  2015, 469.4, 0, 0, 1, 0, 'GLC 63 S'],
    [510,  1932, 471.7, 0, 0, 1, 0, 'Stelvio QV'],
    [570,  2250, 479.7, 0, 0, 1, 0, 'Cayenne Turbo S'],
]
arr = np.array([[d[0],d[1],d[2],d[3],d[4],d[5],d[6]] for d in data])
names=[d[7] for d in data]
y=np.log(arr[:,2])
X=np.column_stack([np.log(arr[:,0]),np.log(arr[:,1]),arr[:,3],arr[:,4],arr[:,5],arr[:,6]])
m=LinearRegression().fit(X,y)
print('N=',len(data),'intercept=%.4f'%m.intercept_,'coef=',np.round(m.coef_,4),'R2=%.4f'%m.score(X,y))
res=y-m.predict(X)
print('--- PHEV coupe residuals ---')
for i in range(len(data)):
    if arr[i,4]==1 and arr[i,5]==0 and arr[i,6]==0:
        print('%-22s lap=%6.1f  pred=%6.1f  resid=%+6.2f%%'%(names[i],arr[i,2],np.exp(m.predict(X[i:i+1])[0]),res[i]*100))
print('--- all coupe residuals sorted ---')
idx=[i for i in range(len(data)) if arr[i,5]==0 and arr[i,6]==0]
for i in sorted(idx,key=lambda k:res[k]):
    print('%-22s hp=%4.0f kg=%4.0f lap=%6.1f resid=%+6.2f%%'%(names[i],arr[i,0],arr[i,1],arr[i,2],res[i]*100))
print('--- GW predictions ---')
def pred(hp,kg,phev=1,ev=0,suv=0,sedan=0):
    x=np.array([np.log(hp),np.log(kg),ev,phev,suv,sedan])
    t=np.exp(m.predict(x.reshape(1,-1))[0])
    return t
for hp in [1200]:
    for kg in [1750,1800,1850,1900,2000]:
        for phev in [1,0]:
            t=pred(hp,kg,phev)
            print('hp=%d kg=%d PHEV=%d -> base %.1fs = %d:%05.2f'%(hp,kg,phev,t,int(t//60),t%60))
print('--- anchors ---')
print('1200/1850 PHEV base and residual scenarios:')
for kg in [1800,1850,1900]:
    b=pred(1200,kg,1)
    print('kg=%d base %.1f'%(kg,b),[('%.1f%%'%r, '%.1f'%(b*np.exp(r/100))) for r in [-2,-1,0,1,2,3,4,5]])
print('--- reference cars base from model (no residual) ---')
for nm,hp,kg,phev in [('SF90',1000,1570,1),('SF90 XX',1030,1560,1),('296 GTB',830,1621,1),('918',887,1671,1),('AMG ONE',1063,1720,1),('GT3 600/1300 (race)',600,1300,0)]:
    t=pred(hp,kg,phev)
    print('%-22s %4.0f/%4.0f base %.1fs (%d:%05.2f)'%(nm,hp,kg,t,int(t//60),t%60))
