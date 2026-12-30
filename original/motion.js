'use strict';
const motionPreference=matchMedia('(prefers-reduced-motion: reduce)');
const motionButton=document.querySelector('#motion-toggle');
let motionReduced=motionPreference.matches;
try{motionReduced=motionReduced||localStorage.getItem('njd-reduce-motion')==='true';}catch{}
const revealObserver=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('visible');revealObserver.unobserve(entry.target);}}),{threshold:.08,rootMargin:'0px 0px -25px 0px'});
function observeReveals(){document.querySelectorAll('.section-title,.vision-statement h2,.vision-statement>p,.feature-intro,.story-tile,.project-card,.wallpaper-heading,.wallpaper-card,.about-image,.about>div:last-child,.service-list article,.contact>h2').forEach((element,index)=>{if(element.classList.contains('reveal'))return;element.classList.add('reveal');element.style.setProperty('--delay',`${index%3*65}ms`);revealObserver.observe(element);});}
function setMotion(){document.documentElement.classList.toggle('motion-off',motionReduced);document.documentElement.classList.toggle('motion-ready',!motionReduced);motionButton.setAttribute('aria-pressed',String(motionReduced));motionButton.textContent=motionReduced?'Enable motion':'Reduce motion';updateScroll();}
motionButton.addEventListener('click',()=>{motionReduced=!motionReduced;try{localStorage.setItem('njd-reduce-motion',String(motionReduced));}catch{}setMotion();});
motionPreference.addEventListener('change',e=>{motionReduced=e.matches;setMotion();});
let framePending=false;const background=document.querySelector('.cinema-background'),progress=document.querySelector('.scroll-progress');
function updateScroll(){framePending=false;const total=document.documentElement.scrollHeight-innerHeight;progress.style.transform=`scaleX(${total>0?scrollY/total:0})`;if(background&&!motionReduced&&scrollY<innerHeight*1.5)background.style.transform=`translateY(${scrollY*.17}px) scale(${1+Math.min(scrollY/innerHeight,.9)*.12})`;}
addEventListener('scroll',()=>{if(!framePending){framePending=true;requestAnimationFrame(updateScroll);}},{passive:true});
if(document.querySelector('#portfolio'))new MutationObserver(observeReveals).observe(document.querySelector('#portfolio'),{childList:true});
if(document.querySelector('#impact-projects'))new MutationObserver(observeReveals).observe(document.querySelector('#impact-projects'),{childList:true});
observeReveals();setMotion();
