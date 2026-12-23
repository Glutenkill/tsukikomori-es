import subprocess,sys
for s in sys.argv[1:]:
    t=subprocess.run(['python3','/home/claude/tsuki/tools/ver.py',s,'0','200'],capture_output=True,text=True).stdout
    t=t.replace('。·','。').replace('…·…·…·…·','…*').replace('、·','、').replace('…·…·','…+')
    p=['']
    for l in t.split('\n'):
        if len((p[-1]+l).encode())>29300:p.append('')
        p[-1]+=l+'\n'
    for i,x in enumerate(p):open(f'/tmp/s{s}_{i}','w').write(x)
    print(s,len(p))
