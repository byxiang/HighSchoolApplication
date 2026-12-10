import re, sys, json, urllib.request, os

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
OUT = r'C:\Cassie\HighSchoolExam\work\h5'

def get(url, timeout=40):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=timeout).read()

def text(b):
    return b.decode('utf-8', 'ignore')

def dump(name, b):
    p = os.path.join(OUT, name)
    open(p, 'wb').write(b)
    return p

if __name__ == '__main__':
    url = sys.argv[1]
    b = get(url)
    print('LEN', len(b))
    dump('resp.bin', b)
