from pathlib import Path
from tempfile import mkdtemp
import webbrowser

HTML = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>A rose made of I love you</title>
<style>
  body{margin:0;background:#000;color:#efb5c5}
  canvas{display:block;width:100vw;height:100dvh}
  nav{position:fixed;right:16px;bottom:16px;display:flex;gap:8px}
  button{background:#000;color:inherit;border:1px solid #65404b;
    border-radius:20px;padding:7px 12px;cursor:pointer}
</style>
<canvas aria-label="A rose drawn in translations of I love you, with You are beautiful in white at its center"></canvas>
<nav><button id="replay">Replay</button><button id="full">Full screen</button></nav>
<script>
const canvas = document.querySelector('canvas');
const ctx = canvas.getContext('2d');

const phrases = [
  'I love you','Te amo','Je t’aime','Ich liebe dich','Ti amo','Eu te amo',
  '我爱你','愛してる','사랑해','Я тебя люблю','Я кохаю тебе','Kocham cię',
  'Ik hou van jou','Jag älskar dig','Jeg elsker dig','Rakastan sinua',
  'Seni seviyorum','Σ’ αγαπώ','أحبك','دوستت دارم','אני אוהב אותך',
  'मुझे तुमसे प्यार है','আমি তোমাকে ভালোবাসি','میں تم سے محبت کرتا ہوں',
  'நான் உன்னை காதலிக்கிறேன்','Anh yêu em','ฉันรักคุณ','Aku cinta kamu',
  'Mahal kita','Nakupenda','Ngiyakuthanda','Waan ku jeclahay',
  'Szeretlek','Miluji tě','Ľúbim ťa','Te iubesc','Ljubim te',
  'Volim te','Ég elska þig','Rwy’n dy garu di','Is breá liom tú',
  'Maite zaitut','T’estimo','Mi amas vin','Unë të dua','Ես սիրում եմ քեզ',
  'მიყვარხარ','Мен сені сүйемін','Би чамд хайртай','म तिमीलाई माया गर्छु',
  'ខ្ញុំស្រឡាញ់អ្នក','Aroha ahau ki a koe','Aloha wau iā ʻoe','እወድሃለሁ'
];

const tau = 2*Math.PI;
const mix = (a,b,t) => a+(b-a)*t;

// Four control points define each cubic Bézier curve.
function bezier(a,b,c,d,t) {
  const u=1-t;
  return u*u*u*a+3*u*u*t*b+3*u*t*t*c+t*t*t*d;
}

function cubic(a,b,c,d) {
  return t=>[
    bezier(a[0],b[0],c[0],d[0],t),
    bezier(a[1],b[1],c[1],d[1],t)
  ];
}

let layers=[], language=0, started, pending;

// Space whole phrases by distance and rotate them along the curve.
function lettering(layer,curve,size,color,begin,duration,featured=false) {
  const samples=[];
  let length=0;
  for(let i=0;i<=140;i++){
    const [x,y]=curve(i/140);
    if(i)length+=Math.hypot(x-samples[i-1].x,y-samples[i-1].y);
    samples.push({x,y,length});
  }

  const font=(featured?'italic 600 ':'')+size+'px Georgia, "Noto Sans", serif';
  ctx.font=font;
  let distance=size*.12, i=1;

  while(distance<length){
    const room=length-distance;
    if(room<size*1.35)break;

    const text=phrases[(language++*17)%phrases.length];
    const span=Math.min(ctx.measureText(text).width,room);
    const middle=distance+span/2;
    while(i<samples.length-1 && samples[i].length<middle)i++;

    const a=samples[i-1], b=samples[i];
    const f=(middle-a.length)/(b.length-a.length);
    let angle=Math.atan2(b.y-a.y,b.x-a.x);
    if(angle>Math.PI/2)angle-=Math.PI;
    if(angle<-Math.PI/2)angle+=Math.PI;

    layer.words.push({
      text,font,color,
      x:mix(a.x,b.x,f),y:mix(a.y,b.y,f),
      angle,width:span,at:begin+duration*middle/length
    });
    distance+=span+size*.20;
  }
}

function prepare(){
  const bounds=canvas.getBoundingClientRect();
  const ratio=Math.min(devicePixelRatio||1,2);
  canvas.width=Math.round(bounds.width*ratio);
  canvas.height=Math.round(bounds.height*ratio);
  ctx.setTransform(ratio,0,0,ratio,canvas.width/2,canvas.height*.35);

  const scale=Math.min(bounds.width*.31,bounds.height*.29);
  ctx.scale(scale,scale);
  layers=[];
  language=0;

  const greenery={words:[]};
  layers.push(greenery);
  const stemColors=['#488b56','#67bf72','#b3ef99','#77d68e','#3d985f'];

  for(let i=0;i<5;i++){
    const x=(i-2)*.035;
    lettering(greenery,cubic(
      [x,2.09],[x+.29,1.60],[x-.24,1.00],[x-.05,.53]
    ),.045,stemColors[i],.1+i*.08,1.7);
  }

  for(const [side,y,width] of [[1,1.44,.83],[-1,1.77,.70]]){
    for(let row=0;row<9;row++){
      const bow=(row-4)*.053;
      const color=row===4?'#bbec87':row<4?'#76d997':'#409d69';
      lettering(greenery,cubic(
        [.03,y],[side*width*.28,y-.20+bow],
        [side*width*.68,y-.20+bow],[side*width,y-.36]
      ),.042,color,.7+row*.075,.85);
    }
  }

  // Each ring sets the number, size, rotation, and palette of its petals.
  const rings=[
    [9,.10,.13,.88,.41,['#ffbd91','#ff807f','#ee5472','#df4968','#ab2b50']],
    [8,.39,.09,.72,.34,['#ffc2ac','#ff8398','#ef4774','#d54573','#ac2d59']],
    [7,.15,.06,.56,.27,['#ffb5cc','#ff70a1','#dd3888','#c14788','#9f265f']],
    [6,.48,.03,.41,.21,['#ffd1b2','#ff8dad','#ea5787','#d75387','#a72761']],
    [5,.22,.01,.28,.13,['#ffbbad','#ff7299','#df437b','#d04e72','#a73157']],
    [4,.47,0,.16,.085,['#ffe0aa','#ff9d91','#fc6f99','#d85678','#af2d5a']]
  ];

  let index=0;
  for(const [count,offset,base,length,width,colors] of rings){
    for(let i=0;i<count;i++){
      const angle=tau*(i/count+offset);
      const l=length*(1+.064*Math.sin(i*3.7+offset));
      const w=width*(1+.08*Math.cos(i*2.2));

      const path=new Path2D();
      path.moveTo(0,0);
      path.bezierCurveTo(-w*.46,-l*.21,-w*1.22,-l*.66,-w*.82,-l*.86);
      path.bezierCurveTo(-w*.48,-l*1.07,w*.51,-l*1.09,w*.80,-l*.86);
      path.bezierCurveTo(w*1.16,-l*.65,w*.49,-l*.25,0,0);
      path.closePath();

      const at=1.3+index++*.132;
      const layer={words:[],path,angle,base,at};
      layers.push(layer);

      for(let row=0;row<22;row++){
        const depth=row/21;
        const half=w*(.79-.49*depth);
        const edge=-l*(.91-.72*depth);
        const crest=edge-l*(.17-.11*depth);
        const accent=row%3===0;
        const size=Math.min(.049,l*.10)*(1-depth*.28)*(accent?1:.70);
        const color=colors[Math.min(Math.floor(row/5),4)];

        lettering(layer,cubic(
          [-half,edge],[-half*.56,crest],
          [half*.51,crest-l*.023],[half,edge]
        ),size,color,at+row*.018,.48,accent);
      }
    }
  }

  const center={words:[]};
  layers.push(center);
  lettering(center,t=>{
    const radius=mix(.106,.012,t);
    const angle=tau*(.18+1.75*t);
    return [radius*Math.cos(angle),radius*Math.sin(angle)];
  },.027,'#ffb68f',6.65,.85,true);

  cancelAnimationFrame(pending);
  pending=requestAnimationFrame(draw);
}

function draw(now){
  const time=(now-started)/1000;
  ctx.save();
  ctx.setTransform(1,0,0,1,0,0);
  ctx.clearRect(0,0,canvas.width,canvas.height);
  ctx.restore();

  for(const layer of layers){
    if(layer.path && time<layer.at)continue;

    ctx.save();
    if(layer.path){
      ctx.rotate(layer.angle);
      ctx.translate(0,-layer.base);
      ctx.fillStyle='#000';
      ctx.globalAlpha=Math.min(1,(time-layer.at)*5);
      ctx.fill(layer.path);
      ctx.clip(layer.path);
    }

    ctx.textAlign='center';
    ctx.textBaseline='middle';
    for(const word of layer.words){
      if(time<=word.at)continue;

      ctx.save();
      ctx.translate(word.x,word.y);
      ctx.rotate(word.angle);
      ctx.globalAlpha=Math.min(1,(time-word.at)*4);
      ctx.fillStyle=word.color;
      ctx.font=word.font;
      ctx.fillText(word.text,0,0,word.width);
      ctx.restore();
    }
    ctx.restore();
  }

  if(time>7.35){
    ctx.save();
    const fade=Math.min(1,(time-7.35)/.75);
    ctx.globalAlpha=fade*fade*(3-2*fade);
    ctx.textAlign='center';
    ctx.textBaseline='middle';
    ctx.font='italic 600 0.205px Georgia, serif';
    ctx.lineJoin='round';
    ctx.lineWidth=.023;
    ctx.strokeStyle='#19050f';
    ctx.fillStyle='#ffffff';
    ctx.strokeText('You are beautiful',0,.017,1.43);
    ctx.fillText('You are beautiful',0,.017,1.43);
    ctx.restore();
  }

  if(time<9)pending=requestAnimationFrame(draw);
}

document.querySelector('#replay').onclick=()=>{
  started=performance.now();
  cancelAnimationFrame(pending);
  pending=requestAnimationFrame(draw);
};

document.querySelector('#full').onclick=async()=>{
  if(document.fullscreenElement)await document.exitFullscreen();
  else await document.documentElement.requestFullscreen();
};

addEventListener('resize',prepare);
started=performance.now();
prepare();
</script>
"""

if __name__ == "__main__":
    page = Path(mkdtemp(prefix="love-rose-")) / "rose.html"
    page.write_text(HTML, encoding="utf-8")
    print(page)
    webbrowser.open(page.as_uri())