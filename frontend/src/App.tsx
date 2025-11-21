import React, { useState, useEffect } from 'react';

export default function App(){
    const [logs, setLogs] = useState<string[]>([]);
    const [running, setRunning] = useState(false);

    useEffect(()=>{
        // no-op
    },[]);

    function append(msg:string){
        setLogs(l=>[msg,...l].slice(0,50));
    }

    async function startAutoApply(){
        setRunning(true);
        setLogs([]);
        try {
            const resp = await fetch('http://localhost:8000/autoapply', {
                method: 'POST',
                headers: {'Content-Type':'application/json'},
                body: JSON.stringify({user_id:'demo-user'})
            });
            if (!resp.ok){
                append('Error starting run: '+resp.statusText);
                setRunning(false);
                return;
            }
            // Read SSE stream
            const reader = resp.body!.getReader();
            const decoder = new TextDecoder();
            let buffer = '';
            while(true){
                const {value, done} = await reader.read();
                if (done) break;
                buffer += decoder.decode(value, {stream:true});
                let parts = buffer.split('\n\n');
                buffer = parts.pop()||'';
                for(const p of parts){
                    if (p.startsWith('data:')){
                        const payload = p.replace(/^data:\s*/,'');
                        try{
                            const obj = JSON.parse(payload);
                            append(JSON.stringify(obj));
                        }catch(e){
                            append(payload);
                        }
                    }
                }
            }
        }catch(e:any){
            append('Exception: '+e.message);
        } finally {
            setRunning(false);
        }
    }

    return (
        <div style={{fontFamily:'Arial', padding:20}}>
            <h2>Careerflow.ai — Auto-apply Prototype (FastAPI)</h2>
            <button onClick={startAutoApply} disabled={running} style={{padding:'10px 16px'}}>
                {running? 'Running...':'Start Auto-apply'}
            </button>
            <div style={{marginTop:20}}>
                <h4>Live logs</h4>
                <div style={{height:300, overflow:'auto', border:'1px solid #ddd', padding:10}}>
                    {logs.map((l,i)=>(<div key={i} style={{fontFamily:'monospace', marginBottom:6}}>{l}</div>))}
                </div>
            </div>
        </div>
    );
}
