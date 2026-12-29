"""Encode a silent real-time preview from UE -DumpMovie frames (Windows)."""
from pathlib import Path
import argparse
import cv2
import numpy as np

def main():
    root=Path(__file__).resolve().parents[1]
    parser=argparse.ArgumentParser()
    parser.add_argument('--start',type=int,required=True)
    parser.add_argument('--frames',type=int,default=300)
    parser.add_argument('--fps',type=int,default=30)
    parser.add_argument('--out',default='Breeze')
    args=parser.parse_args()
    directory=root/'Saved/Screenshots/WindowsEditor'
    source=sorted(directory.glob('MovieFrame*.png'))[args.start:args.start+args.frames]
    assert len(source)==args.frames
    h,w=cv2.imread(str(source[0])).shape[:2]
    dest=root/'Preview'/(args.out+'.mp4')
    encoder=cv2.VideoWriter(str(dest),cv2.CAP_MSMF,cv2.VideoWriter_fourcc(*'H264'),args.fps,(w,h))
    assert encoder.isOpened()
    # Track separate bands of the locked-off camera, including a stationary
    # control area on the house. Flow is measured in pixels per 1/6 second.
    regions={'crown':(30,100,360,335),'grass':(303,619,686,718),
             'meadow':(1040,574,1330,671),'window':(1135,336,1202,416)}
    flow={key:[] for key in regions}
    previous=None
    for i,path in enumerate(source):
        frame=cv2.imread(str(path))
        assert frame.shape[:2]==(h,w)
        encoder.write(frame)
        if i%5==0:
            gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
            if previous is not None:
                for key,(x,y,X,Y) in regions.items():
                    roi=np.s_[y:Y,x:X]
                    vec=cv2.calcOpticalFlowFarneback(previous[roi],gray[roi],None,.5,3,15,3,5,1.1,0)
                    flow[key].append(np.percentile(np.abs(vec[:,:,0]),92))
            previous=gray
    encoder.release()
    movie=cv2.VideoCapture(str(dest))
    count=0
    while movie.grab():count+=1
    print('Decoded',count,w,h,'fps',movie.get(cv2.CAP_PROP_FPS),'bytes',dest.stat().st_size)
    assert count==len(source)
    for key,values in flow.items():
        print(key,'median and peak',np.round([np.median(values),np.max(values)],2),
              'peak at',round(np.argmax(values)*5/args.fps,2))

if __name__=='__main__':main()
