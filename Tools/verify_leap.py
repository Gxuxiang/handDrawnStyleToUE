"""Verify real UE controller runs. See README for how to run the routes."""
import math
from argparse import ArgumentParser
from pathlib import Path
from verify_chapters import read_log, require, values


def course(events):
    def counts(k):
        return values(events,'KEYS '+k)
    require(counts('Ledgers') == [1,2,3], 'Missing one of the three flags')
    require(counts('JumpKind')==[2,3], 'Air or wall charge interrupted')
    require(counts('Doubles')==[0] and events.count('LEAP DOUBLE')==2 and events.index('KEYS Doubles')<events.index('LEAP DOUBLE'),'Second jump fired before release')
    require(counts('WallCount')==[0,2], 'Kicked early or did not alternate between walls')
    require(counts('Stings') == [1,1], 'Expected a sting, then a clean retry')
    require(events.count('LEAP FLAG') == 3, 'Duplicate flag trigger')
    first = events.index('LEAP FLAG')
    second = events.index('LEAP FLAG', first+1)
    walls = events[first+1:second]
    require('LEAP SLOW' not in walls, 'Wall input spent the second jump')
    require([k for k in walls if k in ('LEAP TOUCH','LEAP KICK')] ==
            ['LEAP TOUCH','LEAP KICK']*2, 'Each kick must begin on the wall')
    require('LEAP CONTACT' in events[second:], 'No direct collision')
    require('LEAP READY' in events[events.index('LEAP STUNG')+1:events.index('KEYS Stings')],
            'Sting did not automatically reset the practice lane')
    print('OK: double, two wall jumps, contact sting, recovery, three flags.')


def edge(events):
    def sample(name):
        return values(events,'KEYS '+name)
    require(sample('Doubles')==[0,1], 'Space repeat or extra air jump')
    heights=sample('Height')
    require(heights[0]==0 and heights[1]>120 and heights[2:]==[0,0,0], 'Ground hold, landing or slide failed')
    require(sample('Power')==[1] and sample('JumpKind')==[1,2], 'Lost charge before release')
    require(sample('AimSide')[0]<-.99 and sample('SideSpeed')[0]<-450 and sample('RiseSpeed')[0]>0,
            'Cannot aim back during a charged second jump')
    require(-138<sample('Along')[0]<-90 and sample('WallCount')==[1], 'Buffered wall jump missed')
    require('LEAP DIVE HIT' in events and sample('Stings')==[1], 'No sting after disturbing a bee')
    print('OK: hold, release, reversal, no triple jump, wall buffer, slide and bee dive.')


def courtyard(events):
    def sample(name):
        return values(events,'KEYS '+name)
    x=sample('ForwardPos')
    y=sample('Along')
    a,b,c=sample('ViewYaw')
    require(x[0]>180 and y[0]>100 and x[1]==146, 'Unable to walk around to rear face')
    require(math.isclose(math.hypot(sample('SideSpeed')[0],sample('ForwardSpeed')[0]),455,abs_tol=2),
            'Diagonal speed not normalized')
    require(50<a<95 and a==b and c<b-20, 'Orbit, stop or reverse failed')
    require(y[2]>y[1]+80, 'W did not follow the rotated camera')
    require(sample('AimSide')[0]>.95 and x[2]>95 and sample('Height')==[0,0],
            'False landing outside the platform or failed air steering')
    require(x[3]<-180 and sample('Stings')==[0] and not any('LEAP WARN' in k for k in events),
            'Bees ignored depth separation')
    require(sample('LastWallX')==[1] and sample('ForwardSpeed')[-1]<-400 and sample('WallCount')==[1],
            'Wrong front wall normal or impulse')
    print('OK: depth, rear wall, diagonal speed, camera-relative W, Q/E, depth jump and bee clearance.')


def landing(events):
    order=['LEAP TAKEOFF','LEAP DOUBLE','LEAP TOUCH','LEAP KICK','LEAP LAND','LEAP FLAG']
    require([e for e in events if e in order]==order, 'Missed the double jump into wall kick')
    require(values(events,'KEYS Height')==[398], 'Did not reach the high flag')
    poses=[tuple(map(float,events[i+1:i+6])) for i,e in enumerate(events) if e=='LEAP PAWS']
    require(poses and all(p[0]==398 for p in poses), 'Missing high-platform pose samples')
    contact=next((i for i,p in enumerate(poses) if p[1]==0),-1)
    require(contact>=3 and len(poses)>contact+4, 'Incomplete approach or recovery')
    # Toe joints rest about 7.9 cm above the sole. Allow 1 cm for compression.
    low=min(min(p[2],p[3]) for p in poses)
    require(low>=6.9, f'Paw penetrated platform: joint at {low:.2f} cm')
    require(max(max(p[2],p[3]) for p in poses[contact:])<11,
            'Feet bounced off the platform during the blend to idle')
    require(all(41<p[4]<59 for p in poses[contact:]), 'Torso snapped at touchdown')
    print(f'OK: {len(poses)} high-platform poses, lowest toe joint {low:.2f} cm, no rebound.')


def occlusion(events):
    def sample(key):
        return values(events,'KEYS '+key)
    hits=sample('BlockedA')
    windows=sample('WindowA')
    require(len(hits)==len(windows)==7, 'Incomplete camera coverage test')
    require(sample('ForwardPos')==[-146,146], 'Missed front or rear contact')
    require(sample('Height')==[252], 'Missed platform landing')
    require(hits[0]==hits[-2]==hits[-1]==0 and windows[0]==windows[-2]==windows[-1]==0,
            'Front face, reversed camera or grass cap cut away')
    require(any(0<n<6 and w==0 for n,w in zip(hits[1:3],windows[1:3])),
            'A slight overlap should not cut the corner')
    require(min(hits[3:5])>=6 and windows[3:5]==[1,1], 'Hidden cat not revealed')
    require(sample('WindowB')==[0,1,0] and sample('WindowC')==[0,0,1],
            'Neighbor tower opened without blocking the view')
    require(sample('WindowD')==[0], 'Stale cutout after room switch')
    print('OK: front, corner, rear, opposite view, cap, individual towers and reset.')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('course',type=Path)
    p.add_argument('--edge',type=Path)
    p.add_argument('--free',type=Path)
    p.add_argument('--cover',type=Path)
    p.add_argument('--landing',type=Path,nargs='+')
    args=p.parse_args()
    course(read_log(args.course))
    if args.edge:edge(read_log(args.edge))
    if args.free:courtyard(read_log(args.free))
    if args.cover:occlusion(read_log(args.cover))
    for log in args.landing or []:landing(read_log(log))
