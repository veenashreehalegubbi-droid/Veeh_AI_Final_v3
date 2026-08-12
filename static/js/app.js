
window.Veeh = {
  closeModal(id){ const el=document.getElementById(id); if(el){el.classList.remove("show");el.setAttribute("aria-hidden","true");}},
  openModal(id){ const el=document.getElementById(id); if(el){el.classList.add("show");el.setAttribute("aria-hidden","false");}}
};

document.addEventListener("DOMContentLoaded",()=>{
  document.querySelectorAll(".toast").forEach(t=>setTimeout(()=>t.style.opacity="0",4200));
  const csrf = document.cookie.split('; ').find(x=>x.startsWith('csrftoken='));
  let seen = JSON.parse(localStorage.getItem('veeh_seen_launches')||'[]');
  async function poll(){
    try{
      const r=await fetch('/api/notifications/'); if(!r.ok)return; const data=await r.json();
      for(const n of data.notifications){
        if(!seen.includes(n.id)){
          seen.push(n.id); localStorage.setItem('veeh_seen_launches',JSON.stringify(seen.slice(-50)));
          const title=document.getElementById('launchTitle'), msg=document.getElementById('launchMessage');
          if(title)title.textContent=n.title; if(msg)msg.textContent=n.message;
          if(window.Veeh)window.Veeh.openModal('launchModal'); break;
        }
      }
    }catch(e){}
  }
  if(document.body.dataset.authenticated==='1'){poll();setInterval(poll,30000);}
});

// Number-plate OCR: Tesseract.js runs locally in the browser after the user explicitly selects/captures an image.
window.startPlateOCR = async function(file, outputId, statusId){
  const out=document.getElementById(outputId), status=document.getElementById(statusId);
  if(!file || !out)return;
  status && (status.textContent='Reading number plate…');
  if(!window.Tesseract){
    const s=document.createElement('script'); s.src='https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js';
    document.head.appendChild(s); await new Promise((res,rej)=>{s.onload=res;s.onerror=rej;});
  }
  try{
    const {data:{text}}=await Tesseract.recognize(file,'eng',{logger:m=>{if(status&&m.status)status.textContent=`${m.status} ${Math.round((m.progress||0)*100)}%`;}});
    const clean=text.toUpperCase().replace(/[^A-Z0-9]/g,'');
    const match=clean.match(/(KA|TN|KL|MH|DL|UP|GJ|RJ|MP|AP|TS|WB|HR|PB|CG|OD|BR|JH|UK|AS|GA|CH|HP|JK|SK|TR|MN|AR|ML|MZ|NL|PY|AN|LD)[0-9A-Z]{6,10}/);
    out.value=match?match[0]:clean;
    status && (status.textContent=match?`Detected: ${match[0]}`:'Could not confidently read the plate. Please verify/edit the number.');
  }catch(e){status && (status.textContent='OCR failed. Please enter the registration number manually.');}
};
