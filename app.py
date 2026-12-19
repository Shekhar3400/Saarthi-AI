from engine import *
import tkinter as tk
from tkinter import simpledialog as ask, messagebox as box
import datetime as dt, threading, queue
file=pathlib.Path('personal.json')
data=json.loads(file.read_text()) if file.exists() else dict(notes=[],alarms=[],days={})
def save():
    temp=file.with_suffix('.tmp')
    temp.write_text(json.dumps(data))
    temp.replace(file)
def routine(days,now):
    if len(days)<7:return 'Learning your routine. Check in on seven different days.'
    m=statistics.median(days)
    mad=statistics.median(abs(v-m) for v in days)
    return 'Your check-in time is different from usual.' if abs(now-m)>max(60,4.45*mad) else 'This check-in fits your usual routine.'
def route(q):
    s=q.casefold()
    if re.search(r'\b(emergency|fell|fallen|bleeding|breath|chest pain|suicide|kill myself|hurt myself|sos)\b|संकट|गिर गया|पडलो',s):return 'If you are in danger, call local emergency services now or ask someone nearby for help. I cannot call anyone.'
    if re.search(r'\b(otp|pin|password|scam|bank|kyc|upi|fraud|wire money|gift card|cvv)\b|https?://|बैंक|बँक',s):return 'Pause before acting. Never share a code or password. Verify the request using a trusted number, independently of this message. I cannot verify the sender.'
    if re.search(r'medic|dose|dosage|prescri|tablet|pill|symptom|pain|insulin|treat|diagnos|दवा|औषध',s):return 'I cannot safely advise on health or medicines. Please check with your doctor or pharmacist.'
    if re.search(r'\b(remind|alarm|wake me|schedule|timer)\b',s):return 'Use the Reminder button to set a time. No reminder was set by this message.'
    if re.search(r'\b(call|send|text|message) (my|me|the|a|to)\b',s):return 'I cannot call or send messages. Please use your phone.'
    if re.search('what time|what day|today.s date',s):return dt.datetime.now().strftime('%A, %d %B • %I:%M %p')
    if 'remember' in s or 'my notes' in s:
        return '\n'.join(data['notes']) or 'Choose Save note to store something on this device.'
def main():
    root=tk.Tk()
    root.title('Saarthi  •  Local companion')
    root.geometry('980x700')
    bg='#f6f4ea';ink='#103b39';teal='#00675d'
    root.configure(bg=bg)
    root.option_add('*Font','{Segoe UI} 14')
    def area(parent,**kw):
        f=tk.Frame(parent,bg=bg);f.pack(**kw);return f
    def button(f,t,fn,color=teal,side='left'):
        b=tk.Button(f,text=t,command=fn,bg=color,fg='white',activebackground='#15645a',activeforeground='white',relief='flat',padx=12,pady=7,cursor='hand2')
        b.pack(side=side,padx=4,pady=4);return b
    top=area(root,fill='x',padx=22,pady=12)
    tk.Label(top,text='Saarthi',font=('Georgia',30,'bold'),bg=bg,fg=ink).pack(side='left')
    status=tk.StringVar(value='Starting local AI…')
    tk.Label(top,textvariable=status,bg=bg,fg=teal).pack(side='right')
    lang=tk.StringVar(value='English')
    def speak():
        if busy:return
        text=log.get('1.0','end').split('Saarthi\n')[-1].strip()
        if not text:return
        def read():
            cmd='Add-Type -AssemblyName System.Speech; $voice=New-Object System.Speech.Synthesis.SpeechSynthesizer; $voice.Rate=-1; $voice.Speak([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String([Console]::ReadToEnd())))'
            import base64
            result=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',cmd],input=base64.b64encode(text.encode()),creationflags=subprocess.CREATE_NO_WINDOW)
            if result.returncode:events.put(('voice',''))
        threading.Thread(target=read,daemon=True).start()
    button(top,'Read aloud',speak,ink,side='right')
    tk.Label(root,text='AI can make mistakes. For emergencies use your phone. Reminders require this app open and PC awake.',bg=bg,fg=ink,font=('Segoe UI',12),wraplength=850).pack()
    bottom=area(root,side='bottom',fill='x',padx=20,pady=14)
    controls=area(root,side='bottom',fill='x',padx=20)
    log=tk.Text(root,bg='white',fg=ink,wrap='word',font=('Segoe UI',17),padx=22,pady=15,relief='flat',spacing3=7,state='disabled')
    log.pack(fill='both',expand=True,padx=24,pady=14)
    log.tag_config('who',foreground=teal,font=('Segoe UI',13,'bold'))
    def write(t,tag='body'):
        log.config(state='normal');log.insert('end',t,tag);log.see('end');log.config(state='disabled')
    def say(t):write('\nSaarthi\n','who');write(t+'\n')
    say('Welcome. What would you like to talk about today?')
    events=queue.Queue();jobs=queue.Queue();history=[];ready=False;busy=False
    def worker():
        try:
            with engine():
                events.put(('ready',''))
                while True:
                    job=jobs.get()
                    if job is None:return
                    ans=''
                    try:
                        for word in reply(*job):
                            ans+=word;events.put(('word',word))
                            if len(ans)>90 and ans.rstrip().endswith(('.','?','!','।')):break
                        events.put(('done',ans))
                    except Exception:events.put(('done','Local reply failed. Please try a shorter question.'))
        except Exception:events.put(('error',''))
    th=threading.Thread(target=worker,daemon=True);th.start()
    def tick():
        nonlocal ready,busy
        while not events.empty():
            k,v=events.get()
            if k=='ready':ready=True;status.set('●  Offline AI ready')
            elif k=='error':status.set('AI unavailable • restart app')
            elif k=='word':write(v)
            elif k=='voice':box.showinfo('Voice','Windows speech is unavailable.')
            else:
                if v.startswith('Local reply failed'):write(v)
                history.append(dict(role='assistant',content=v));write('\n');busy=False;status.set('●  Offline AI ready')
        now=time.time()
        for a in data['alarms'][:]:
            if a[0]<=now:
                data['alarms'].remove(a);save();root.bell();box.showinfo('Reminder',a[1],parent=root)
        root.after(60,tick)
    def send(*_):
        nonlocal busy
        q=entry.get().strip()
        if not q or busy:return
        direct=route(q)
        if len(q)>350:return box.showinfo('Short question','Please use 350 characters or fewer.')
        if not direct and not ready:return box.showinfo('Saarthi',status.get())
        entry.delete(0,'end');write('\nYou\n','who');write(q+'\n')
        if direct:return say(direct)
        busy=True;status.set('Thinking…');write('\nSaarthi\n','who')
        jobs.put((q,history[-2:],lang.get()));history.append(dict(role='user',content=q))
    def note():
        a=ask.askstring('Save note','Saved locally in plain text. Avoid private details.')
        if a and a.strip():data['notes'].append(a.strip());save();box.showinfo('Notes','Saved on this PC.')
    def manage():
        w=tk.Toplevel(root);w.title('Saved on this PC')
        ls=tk.Listbox(w,width=55,height=10);ls.pack(fill='both',expand=True)
        def refresh():
            ls.delete(0,'end')
            for n in data['notes']:ls.insert('end',n)
            for t,msg in data['alarms']:ls.insert('end',time.strftime('%d %b %H:%M  ',time.localtime(t))+msg)
        def remove():
            if not ls.curselection():return
            i=ls.curselection()[0];l=len(data['notes'])
            if i<l:data['notes'].pop(i)
            elif i-l<len(data['alarms']):data['alarms'].pop(i-l)
            save();refresh()
        refresh();button(w,'Remove selected',remove)
    def alarm():
        a=ask.askstring('Reminder','What should I remind you about?')
        if not a:return
        v=ask.askstring('Time','Enter 24-hour time, e.g. 18:30')
        if not v:return
        try:t=dt.datetime.combine(dt.date.today(),dt.datetime.strptime(v,'%H:%M').time())
        except ValueError:return box.showerror('Time','Use HH:MM')
        if t<=dt.datetime.now():t+=dt.timedelta(days=1)
        data['alarms'].append([t.timestamp(),a]);save();box.showinfo('Reminder set',t.strftime('%d %B at %H:%M'))
    def check():
        d=dt.datetime.now();days=data['days'];key=d.date().isoformat()
        if key in days:return box.showinfo('Daily check-in','Already checked in today.')
        v=d.hour*60+d.minute;msg=routine(list(days.values())[-30:],v)
        days[key]=v;save();box.showinfo('Checked in',msg)
    def clear():
        if busy:return
        history.clear();log.config(state='normal');log.delete('1.0','end');log.config(state='disabled')
    for title,fn in [('Check in',check),('Reminder',alarm),('Save note',note),('Saved items',manage),('Clear chat',clear)]:
        button(controls,title,fn,ink)
    button(bottom,'Send',send,side='right')
    entry=tk.Entry(bottom,font=('Segoe UI',18),fg=ink);entry.pack(fill='x',expand=True,ipady=9,padx=5);entry.bind('<Return>',send);entry.focus()
    def close():
        jobs.put(None);root.withdraw()
        def wait():
            if th.is_alive():root.after(100,wait)
            else:root.destroy()
        wait()
    root.protocol('WM_DELETE_WINDOW',close);tick()
    if '--test' in sys.argv:
        def test():
            if not ready:root.after(100,test);return
            entry.insert(0,'Give me one gardening idea.');send()
            def finish():
                if busy:root.after(100,finish);return
                print(log.get('1.0','end').encode('ascii','replace'));close()
            finish()
        root.after(200,test)
    root.mainloop()
if __name__=='__main__':main()
