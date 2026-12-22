const pillars=[
 {n:"01",t:"Aging clocks & biomarkers",s:"Measure biological aging reliably.",q:"Can we measure aging accurately enough to know whether an intervention truly works?",m:"Open benchmark comparing validated epigenetic, proteomic, and functional aging measures."},
 {n:"02",t:"Cellular senescence",s:"Understand cells that stop dividing but keep signaling.",q:"When should senescent cells be removed, reprogrammed, or left alone?",m:"Evidence map of senescence markers, benefits, and safety risks across tissues."},
 {n:"03",t:"Epigenetic reprogramming",s:"Study how cell identity and age information change.",q:"Can youthful gene-expression patterns be restored without losing cell identity or causing tumors?",m:"Safety-first review of partial reprogramming evidence in cells and animals."},
 {n:"04",t:"Mitochondria & metabolism",s:"Restore cellular energy and quality control.",q:"Which mitochondrial failures drive aging, and which are consequences?",m:"Comparative dataset linking mitochondrial function to tissue resilience."},
 {n:"05",t:"Regeneration & stem cells",s:"Repair tissues that no longer repair themselves.",q:"How can regeneration be restored without uncontrolled growth?",m:"Map of regenerative capacity by tissue, age, and model organism."},
 {n:"06",t:"Immunity & resilience",s:"Keep defense systems young, precise, and calm.",q:"Can immune aging and chronic inflammation be reversed safely?",m:"Review of immune-age biomarkers and intervention evidence."}
];
const grid=document.getElementById('pillarsGrid'),detail=document.getElementById('pillarDetail');
function show(i){document.querySelectorAll('.pillar').forEach((e,j)=>e.classList.toggle('active',i===j));const p=pillars[i];detail.innerHTML=`<h3>${p.t}</h3><p><strong>Central question:</strong> ${p.q}</p><p><strong>First milestone:</strong> ${p.m}</p>`}
pillars.forEach((p,i)=>{const b=document.createElement('button');b.className='pillar';b.innerHTML=`<b>PILLAR ${p.n}</b><h3>${p.t}</h3><p>${p.s}</p>`;b.onclick=()=>show(i);grid.appendChild(b)});show(0);
