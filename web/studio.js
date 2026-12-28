let glide, meshReady;
function loadLocal(src){
  return new Promise((resolve,reject)=>{
    const tag=document.createElement("script");
    tag.src=src; tag.onload=resolve; tag.onerror=reject;
    document.head.append(tag);
  });
}
function setupStudio(media){
  media.add("(prefers-reduced-motion:no-preference)",()=>{
    const lenis=glide=new Lenis({autoRaf:false,lerp:.115,prevent:node=>node.closest?.("dialog,nav,.scroll,select")});
    const frame=t=>lenis.raf(t*1000);
    lenis.on("scroll",ScrollTrigger.update);
    gsap.ticker.add(frame);
    gsap.from(".finding-copy > *, .ledger",{y:32,opacity:0,duration:.72,stagger:.07,ease:"power3.out",scrollTrigger:{trigger:".verdict",start:"top 78%",once:true}});
    gsap.from(".ledger i",{scaleX:0,transformOrigin:"left",duration:1,stagger:.09,ease:"power3.out",scrollTrigger:{trigger:".ledger",start:"top 90%",once:true}});
    for(const row of document.querySelectorAll(".directory a")){
      gsap.from(row,{y:18,opacity:0,duration:.5,clearProps:"transform,opacity",scrollTrigger:{trigger:row,start:"top 98%",once:true}});
    }
    return ()=>{gsap.ticker.remove(frame);lenis.destroy();glide=null};
  });
  media.add("(prefers-reduced-motion:no-preference) and (min-width:960px)",()=>{
    const host=document.querySelector(".mesh");
    let active=false, effect;
    const syncMesh=async entry=>{
      active=entry.isIntersecting;
      if(!active){effect?.destroy();effect=null;return}
      if(!window.WebGLRenderingContext || navigator.connection?.saveData)return;
      try{
        meshReady??=loadLocal("three.min.js").then(()=>loadLocal("vanta.net.min.js"));
        await meshReady;
        if(!active||effect||!host.isConnected)return;
        effect=VANTA.NET({el:host,backgroundColor:parseInt(getComputedStyle(host).getPropertyValue('--poster').trim().slice(1),16),color:parseInt(getComputedStyle(host).getPropertyValue('--net').trim().slice(1),16),points:10,spacing:16,maxDistance:22,showDots:true,scale:1.35,touchControls:false,gyroControls:false});
      }catch{host.hidden=true}
    };
    const watch=new IntersectionObserver(([entry])=>syncMesh(entry),{rootMargin:"80px"});
    function recolour(){
      if(!active)return;
      effect?.destroy(); effect=null;
      syncMesh({isIntersecting:true});
    }
    window.addEventListener("editionchange",recolour);
    watch.observe(host);
    return ()=>{active=false;window.removeEventListener("editionchange",recolour);watch.disconnect();effect?.destroy()};
  });
}
