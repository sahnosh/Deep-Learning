"""Minimal CPU executor for the pinned Bina 0.2 inference graph."""
import hashlib
import json
import math
import struct
import numpy as np
import torch
import torch.nn.functional as F


def value(obj):
    v=obj['D']
    if isinstance(v,list):
        return [value(x) if isinstance(x,dict) else x for x in v]
    return v


class Graph:
    def __init__(self, directory):
        torch.set_num_threads(4)
        graph=(directory/'inference.json').read_bytes()
        assert hashlib.sha256(graph).hexdigest()=='4f0c41b21815a2e2b52acf077f4749124285b2daf2cef0ada426f999eb026395'
        ops=json.loads(graph)['program']['regions'][0]['blocks'][0]['ops']
        self.weights={0:None}
        weights=(directory/'inference.pdiparams').read_bytes()
        assert hashlib.sha256(weights).hexdigest()=='4f84e43243e9bb2a6b5617da2a22c071f5ebf2db489c1fb55d7e3dd1e2dc99e3'
        pos=0
        for op in sorted([o for o in ops if o['#']=='p'],key=lambda o:o['A'][3]):
            shape=op['O']['TT']['D'][1]
            pos+=20+struct.unpack_from('<I',weights,pos+16)[0]
            num=math.prod(shape)
            arr=np.frombuffer(weights,dtype='<f4',count=num,offset=pos).copy().reshape(shape)
            self.weights[op['O']['%']]=torch.from_numpy(arr)
            pos+=num*4
        assert pos==len(weights)
        self.ops=[(o['#'][2:],o['O'][0]['%'],[i['%'] for i in o['I']],
                   {item['N']:value(item['AT']) for item in o['A'] if item['N']!='struct_name'})
                   for o in ops if o['#']!='p']

    @torch.inference_mode()
    def __call__(self,inputs):
        vals=self.weights.copy()
        for name,dest,keys,a in self.ops:
            v=[vals[k] for k in keys]
            x=v[0] if v else None
            if name=='data': y=torch.from_numpy(inputs)
            elif name in ('conv2d','depthwise_conv2d'):
                if a['padding_algorithm']=='SAME':
                    x=F.pad(x,(0,v[1].size(3)-1,0,v[1].size(2)-1))
                y=F.conv2d(x,v[1],stride=a['strides'],padding=a['paddings'],groups=a['groups'])
            elif name in ('full','full_int_array'): y=a['value']
            elif name=='reshape': y=x.reshape([s if s else x.size(i) for i,s in enumerate(v[1])])
            elif name=='add': y=x+v[1]
            elif name=='relu': y=x.relu()
            elif name=='pool2d':
                if a['adaptive']: y=F.adaptive_avg_pool2d(x,v[1])
                else: y=F.max_pool2d(F.pad(x,(0,v[1][1]-1,0,v[1][0]-1),value=-float('inf')),v[1],1)
            elif name=='combine': y=v
            elif name=='concat': y=torch.cat(x,int(v[1]))
            elif name=='mean': y=x.mean(tuple(v[1]),keepdim=True)
            elif name=='hardsigmoid': y=F.hardsigmoid(x)
            elif name in ('scale','multiply'): y=x*v[1]
            elif name=='gelu': y=F.gelu(x)
            elif name=='batch_norm_': y=F.batch_norm(*v,eps=a['epsilon'])
            elif name=='swish': y=F.silu(x)
            elif name=='flatten': y=x.flatten(a['start_axis'],a['stop_axis'])
            elif name=='transpose': y=x.permute(a['perm'])
            elif name=='layer_norm': y=F.layer_norm(x,(x.size(-1),),v[1],v[2],a['epsilon'])
            elif name=='matmul': y=(x.mT if a['transpose_x'] else x)@(v[1].mT if a['transpose_y'] else v[1])
            elif name=='slice': y=x[v[1][0]]
            elif name=='softmax': y=x.softmax(a['axis'])
            elif name=='dropout': y=x
            elif name=='squeeze': y=x.squeeze(v[1][0])
            elif name=='fetch': return x.numpy()
            else: raise ValueError(name)
            vals[dest]=y
