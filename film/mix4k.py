"""one 4K file with no seam at midnight: everything before the grand finale is enlarged from the 1080p pieces, the finale is real 4K.
   python3 film/mix4k.py out/show out/finale4k final.mp4 song.mp3      (pieces of the finale replace the 1080p ones that have the same number)"""
import sys,os,subprocess
A,B,F=sys.argv[1:4];song=sys.argv[4] if len(sys.argv)>4 else None;D='out/mix4k';os.makedirs(D,exist_ok=True);ok=lambda d:sorted(x for x in os.listdir(d) if x.endswith('.mp4') and 'part' not in x);big=ok(B);first=big[0];L=[]
for x in ok(A):
    if x>=first:continue
    o=f'{D}/{x}';L.append(os.path.abspath(o))
    if not os.path.exists(o):subprocess.check_call(['ffmpeg','-v','error','-y','-i',f'{A}/{x}','-vf','scale=3840:2160:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','19','-preset','veryfast','-x264-params','aq-mode=3:keyint=45','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o+'.part.mp4']);os.replace(o+'.part.mp4',o)
L+=[os.path.abspath(f'{B}/{x}') for x in big];open(D+'/list.txt','w').write(''.join(f"file '{x}'\n" for x in L));snd=['-i',song,'-map','0:v','-map','1:a','-c:a','aac','-b:a','256k','-shortest'] if song else []
subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'/list.txt',*snd,'-c:v','copy','-movflags','+faststart',F]);print(F,round(os.path.getsize(F)/1e6),'MB')
