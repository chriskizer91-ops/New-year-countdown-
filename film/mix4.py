"""one 4K file with no seam at midnight, as film/mix4k.py makes it, but the picture may go on after the song is over: silence, not a cut.
   python3 film/mix4.py out/show4 out/finale4k part4.mp4 song.mp3      (pieces of the finale replace the 1080p ones that have the same number; without the second folder: '-')"""
import sys,os,subprocess
def pieces(d):return sorted(x for x in os.listdir(d) if x.endswith('.mp4') and 'part' not in x)
def count(f):return int(subprocess.check_output(['ffprobe','-v','error','-count_packets','-select_streams','v:0','-show_entries','stream=nb_read_packets','-of','csv=p=0',f]).decode().strip().strip(','))
def main(A,B,F,song=None,size=(3840,2160),fps=30):
    D=os.path.join(os.path.dirname(os.path.abspath(A)),'mix4');os.makedirs(D,exist_ok=True);big=pieces(B) if B!='-' else [];first=big[0] if big else '99999.mp4';L=[]
    for x in pieces(A):
        if x>=first:continue
        if B=='-':L.append(os.path.abspath(f'{A}/{x}'));continue
        o=f'{D}/{x}';L.append(os.path.abspath(o))
        if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(f'{A}/{x}'):subprocess.check_call(['ffmpeg','-v','error','-y','-i',f'{A}/{x}','-vf',f'scale={size[0]}:{size[1]}:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','19','-preset','veryfast','-x264-params','aq-mode=3:keyint=45','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o+'.part.mp4']);os.replace(o+'.part.mp4',o)
    L+=[os.path.abspath(f'{B}/{x}') for x in big];n=0
    for x in L:                                                                                     # a missing piece would shift the picture against the song
        a=int(os.path.basename(x)[:5]);assert a==n or not n and a==0,f'a piece is missing before {x}: pictures {n} to {a}';n+=count(x)
    open(D+'/list.txt','w').write(''.join(f"file '{x}'\n" for x in L));snd=['-i',song,'-map','0:v','-map','1:a','-af','apad','-c:a','aac','-b:a','256k'] if song else []
    subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'/list.txt',*snd,'-c:v','copy','-t',f'{n/fps:.4f}','-movflags','+faststart',F]);print(F,n,'pictures',round(n/fps,2),'s',round(os.path.getsize(F)/1e6),'MB')
if __name__=='__main__':main(*sys.argv[1:5])
