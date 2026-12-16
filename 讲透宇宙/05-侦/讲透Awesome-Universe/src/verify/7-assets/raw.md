**游戏性分析（30字）**：赘婿实为统帅，权力回卷+限时查证，签字/调令/追凶三难定生死。
**玩法选型理由（一个方向）**：单文件文字冒险（C 风格终端）。原著爽点在「信息反转与权力降临」，文本分支即可承载第一道令、取证、追凶vs救人抉择，无需实时操作；终端界面天然代入「北境九军医疗总署终端」的统帅视角。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>破铁 · 北境九军统帅终端 v9.0</title>
<style>
  :root{
    --g:#3dff77; --gdim:#1f9a4d; --bg:#031008;
    --amber:#ffc94d; --red:#ff5b5b; --cyan:#59e6ff;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  html,body{height:100%}
  body{
    background:#000;
    font-family:"Cascadia Mono","Consolas","Menlo","Courier New","Noto Sans Mono CJK SC","SimHei",monospace;
    color:var(--g);
    overflow:hidden;
  }
  #crt{
    position:fixed;inset:0;
    background:
      radial-gradient(120% 90% at 50% 40%, rgba(0,0,0,0) 40%, rgba(0,0,0,.65) 100%),
      var(--bg);
  }
  #crt::before{
    content:"";position:absolute;inset:0;pointer-events:none;
    background:repeating-linear-gradient(0deg, rgba(0,0,0,.25) 0 1px, rgba(0,0,0,0) 1px 3px);
  }
  #crt::after{
    content:"";position:absolute;inset:0;pointer-events:none;
    background:rgba(61,255,119,.03);
    animation:flick 4.6s infinite steps(2);
  }
  @keyframes flick{0%,96%{opacity:.6}97%{opacity:1}98%{opacity:.4}100%{opacity:.7}}
  .wrap{position:relative;z-index:2;height:100%;max-width:920px;margin:0 auto;display:flex;flex-direction:column;padding:10px 16px 12px}
  header{
    display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;
    border-bottom:1px solid var(--gdim);padding:6px 2px;
    font-size:13px;color:var(--gdim);letter-spacing:1px;
  }
  header b{color:var(--g);font-weight:600}
  #restartBtn{cursor:pointer;user-select:none;color:var(--amber);padding:0 4px}
  #restartBtn:hover{background:var(--amber);color:#000}
  #status{
    border-bottom:1px dashed rgba(31,154,77,.6);
    padding:5px 2px;font-size:13px;color:var(--gdim);letter-spacing:.5px;
    display:flex;gap:14px;flex-wrap:wrap;
  }
  #status b{color:var(--cyan);font-weight:600}
  #screen{
    flex:1;overflow-y:auto;padding:14px 4px 6px;
    font-size:clamp(14px,2.2vw,17px);line-height:2;letter-spacing:.5px;
    text-shadow:0 0 7px rgba(61,255,119,.4);
    white-space:pre-wrap;word-break:break-word;cursor:pointer;
  }
  #screen::-webkit-scrollbar{width:8px}
  #screen::-webkit-scrollbar-thumb{background:var(--gdim)}
  p{min-height:1em}
  .dim{color:var(--gdim);text-shadow:none}
  .big{font-size:30px;letter-spacing:10px;color:#bfffd6;text-shadow:0 0 14px rgba(61,255,119,.85)}
  .sub{letter-spacing:5px}
  .alarm{color:var(--red);text-shadow:0 0 10px rgba(255,91,91,.7);font-weight:600}
  .gold{color:var(--amber);text-shadow:0 0 9px rgba(255,201,77,.55)}
  .badge-bad{color:var(--red);text-shadow:0 0 12px rgba(255,91,91,.8);font-weight:700}
  .badge-mid{color:var(--g);font-weight:700}
  .badge-true{color:var(--amber);text-shadow:0 0 14px rgba(255,201,77,.9);font-weight:700}
  .cur{animation:blink 1s steps(1) infinite}
  @keyframes blink{50%{opacity:0}}
  #choices{padding:4px 2px 10px;display:flex;flex-direction:column;gap:6px}
  .opt{cursor:pointer;user-select:none;padding:4px 8px;font-size:clamp(13px,2vw,16px);
    border-left:3px solid transparent;color:var(--g);line-height:1.7}
  .opt:hover{background:var(--g);color:#00150a;text-shadow:none;border-left-color:var(--amber)}
  .opt .key{color:var(--amber);margin-right:6px}
  .opt:hover .key{color:#00150a}
  .opt .lock{color:var(--cyan);margin-right:6px}
  .opt:hover .lock{color:#00150a}
  footer{border-top:1px solid rgba(31,154,77,.5);padding-top:6px;font-size:12px;color:var(--gdim);display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
</style>
</head>
<body>
<div id="crt"></div>
<div class="wrap">
  <header>
    <span>C:\NORTH9\POTIE.EXE ─ <b>北境九军医疗总署 · 统帅终端 v9.0</b></span>
    <span id="restartBtn" title="随时重启">[F2] 重启</span>
  </header>
  <div id="status"></div>
  <div id="screen"></div>
  <div id="choices"></div>
  <footer>
    <span>点击屏幕 / 回车：跳过打字　|　数字键：选择　|　R：重启（结局页）</span>
    <span>改编自微小说《破铁》第一章 // 内部终端</span>
  </footer>
</div>
<script>
(function(){
'use strict';
var screen=document.getElementById('screen'),
    choicesBox=document.getElementById('choices'),
    statusBox=document.getElementById('status');
function wait(ms){return new Promise(function(r){setTimeout(r,ms);});}

var F={};
function resetFlags(){F.order=null;F.sealed=false;F.evidence=0;F.tag='none';F.quiet=false;F.commander=false;}
resetFlags();

var gen=0,skip=false,curNode=null;
var seen=new Set();

var TL={title:'—',n1:'D1·傍晚',n2:'D1·傍晚',signout:'D1·夜',e1:'D+3·夜雨',
        n3:'23:47',n4:'00:58',n5:'01:12',n6:'01:31',e2:'01:34',e3:'01:34',e4:'01:34'};

function updateStatus(){
  var role=F.commander?'北境统帅':'无名赘婿';
  var tagL={none:'胸口',lost:'垃圾桶',hold:'掌心',restored:'已奉还'}[F.tag]||'—';
  statusBox.innerHTML='身份 <b>'+role+'</b>│军牌 <b>'+tagL+
    '</b>│证据 <b>'+F.evidence+'/2</b>│封楼 <b>'+(F.sealed?'已封锁':'─')+
    '</b>│时间 <b>'+(TL[curNode]||'—')+'</b>';
}

var NODES={

title:{
  lines:function(){return [
    {t:'════════════════════════════════',cls:'dim'},
    {t:'          破　　铁',cls:'big'},
    {t:'   PO TIE ─ 北境九军 · 统帅终端',cls:'dim sub'},
    {t:'════════════════════════════════',cls:'dim'},
    {blank:1},
    {t:'> 改编自微小说《破铁》第一章',cls:'dim'},
    {t:'> 权限核验……通过。欢迎回来，统帅。',cls:'dim'},
    {blank:1},
    seen.size>0?{t:'> 已解锁结局 '+seen.size+'/4',cls:'gold'}:null
  ];},
  choices:[{t:'接通终端 · 进入第一章',next:'n1'}]
},

n1:{
  lines:function(){return [
    {t:'【市一院 · 住院部十三楼 · 傍晚】',cls:'dim'},
    {blank:1},
    {t:'心电监护一声，一声，像替谁数着剩下的日子。'},
    {t:'林晚晚躺在白床单里，呼吸薄得像纸。'},
    {t:'入赘五年。这间病房的夜，江辰守了五年。'},
    {t:'门被推开。岳母林秀琴把一份《离婚协议书》砸在他脸上。'},
    {t:'「药王集团出三千万，换晚晚的肾源——条件只有一个：她改嫁，你签字。」'},
    {t:'「签了，晚晚换肾活命，你拿钱走人；不签，你们俩一起烂在这栋楼里。」'},
    {t:'一支笔被塞进江辰手里。'},
    {t:'笔尖悬在「江辰」两个字上方，迟迟没有落下。'},
    {blank:1}
  ];},
  choices:[
    {t:'签字。让她活。',next:'signout'},
    {t:'「啪」——折断笔，把协议推回去。',next:'n2'}
  ]
},

signout:{
  lines:function(){return [
    {t:'江辰签了字。笔画很稳，稳得不像他自己的手。'},
    {t:'林秀琴收起协议，看都没多看他一眼：「早该这么懂事。」'},
    {blank:1},
    {t:'三天后，夜雨。'},
    {t:'江辰独自走出医院大门。身后十三楼的灯，一盏一盏，熄了。'},
    {t:'监护仪的长鸣被雨声盖住。没有人通知他。'},
    {t:'垃圾桶里那半枚军牌，随着果皮，一起被收进了黑色垃圾袋。'}
  ];},
  choices:[{t:'（雨还在下……）',next:'e1'}]
},

e1:{
  end:true,
  lines:function(){return [
    {t:'■■ 结局 · 破铁 ■■',cls:'badge-bad'},
    {blank:1},
    {t:'那天之后，江辰成了真正的破铁。'},
    {t:'三千万买断一个名字。林家的婚礼，办得比讣告还快。'},
    {t:'他后来才知道：那味让心脏停掉的药，停在了他签字后的第三天。'},
    {t:'有些字一旦签下去，人就再也抬不起头了。'},
    {blank:1},
    {t:'—— 坏结局 · 军牌蒙尘 ——',cls:'badge-bad'},
    {t:'已解锁结局 '+seen.size+'/4（共 4 个结局）',cls:'dim'}
  ];},
  choices:[{t:'重启终端 · 重新开始 [R]',restart:true,next:'title'}]
},

n2:{
  lines:function(){return [
    {t:'林秀琴脸色一沉，一把扯住他的衣领——'},
    {t:'「不知好歹的东西！」'},
    {t:'半枚旧军牌连着挂绳被扯断，「当啷」一声，落进垃圾桶。'},
    {t:'「就这块破铁，也配挂在林家女婿的胸口？」'},
    {t:'她摔门而去。病房里只剩监护仪的长音，和垃圾桶里那一点哑光。'},
    {t:'那是他的半条命。另外半条，正躺在床上。'},
    {blank:1}
  ];},
  choices:[
    {t:'弯腰，从果皮和废纸里把它捡出来，擦干净，攥进掌心。',fx:function(){F.tag='hold';},next:'n3'},
    {t:'站着没动。破铁，就让它待在该待的地方。',fx:function(){F.tag='lost';},next:'n3'}
  ]
},

n3:{
  lines:function(){return [
    {t:'【当夜 23:47 · 医院大厅】',cls:'dim'},
    {blank:1},
    {t:'大厅的灯一排一排熄灭。'},
    {t:'十二名黑衣人推开玻璃门，在江辰面前立定，动作齐得像一把尺。'},
    {t:'为首者白手套贴指，抬手敬礼：'},
    {t:'「北境九军医疗总署，奉令恭迎统帅归位。」'},
    F.tag==='lost'
      ?{t:'他俯下身，从垃圾桶里拾回那半枚军牌，掸去浮灰，双手奉还：「此物，不该蒙尘。」'}
      :{t:'他看见江辰掌心攥着的半枚军牌，声音更沉：「五年了，它一日未锈。」'},
    {t:'「五年前，您为夫人封剑。今夜起，北境三百家军医院，听您调遣。」'},
    {t:'端着保温桶路过的林秀琴僵在楼梯口，笑容一寸一寸裂开。'},
    {t:'玄医使垂手而立：「请统帅，下达第一道令。」'},
    {blank:1}
  ];},
  choices:[
    {t:'「查。我夫人这五年的药单，一页一页查。」',fx:function(){F.order='drug';F.evidence++;},next:'n4'},
    {t:'「封楼。扣下全部值班医生的处方签名。」',fx:function(){F.order='seal';F.sealed=true;},next:'n4'},
    {t:'「先按兵不动。我回病房守着她。」',fx:function(){F.order='ward';},next:'n4'}
  ]
},

n4:{
  lines:function(){return [
    {t:'令出如山。黑衣人分成三股，无声没入楼道。'},
    F.order==='drug'?{t:'不到二十分钟，五年药单——一千八百余条记录，连同针剂批号与领用单，一并封进证物袋。'}:null,
    F.order==='seal'?{t:'十三楼每个电梯口都立了人。整栋楼的进出，从此都过北境的眼。'}:null,
    F.order==='ward'?{t:'江辰坐回床边，替她掖了掖被角。门外黑衣人像一排钉进夜里的钉子。'}:null,
    {blank:1},
    {t:'后半夜，档案室。纸页哗哗地翻过去。'},
    {t:'强心、利尿、抗凝、护肾……五年，一千八百条，全都对。'},
    {t:'直到最后一行。'}
  ];},
  choices:[{t:'（看向最后一行）',next:'n5'}]
},

n5:{
  lines:function(){return [
    {t:'【01:12 · 档案室】',cls:'dim'},
    {blank:1},
    {t:'最后一味药：每晚一支，连用七日——今夜，是第七夜。'},
    {t:'江辰的指腹压在那行字上，声音平得吓人：'},
    {t:'「这个药，不治心脏。」'},
    {t:'玄医使接得极低：「它专门让心脏停。」'},
    {t:'处方签名：主治医师，顾青。'},
    {t:'顾青——林晚晚的主治。林秀琴每次见了他，都客客气气。'},
    {t:'而这个人，就在这栋楼里。'},
    {blank:1}
  ];},
  choices:[
    {t:'「调走廊监控。我要他今晚的每一步。」',fx:function(){F.evidence++;},next:'n6'},
    {t:'「谁也别惊动。我上楼，去他办公室等他。」',fx:function(){F.quiet=true;},next:'n6'},
    {t:'查封批号领用记录，同时盯死安全梯。',lock:true,cond:function(){return F.sealed;},fx:function(){F.evidence++;},next:'n6'}
  ]
},

n6:{
  lines:function(){return [
    {t:'【01:31 · 十三楼 · 走廊】',cls:'dim'},
    {blank:1},
    F.quiet?{t:'主治医办公室的门虚掩着，椅子还带着余温——人，刚走。'}:null,
    F.evidence>=1?{t:'监控回放：00:40，白大褂上了十三楼。此刻——'}:null,
    {t:'电梯门开。走廊尽头，一个白大褂的背影正拐向安全梯。'},
    {t:'不高，左肩微沉，病历夹抱在左臂。'},
    {t:'顾青。'},
    {t:'也就在这一刻——'},
    {t:'「嘀————————————」',cls:'alarm'},
    {t:'病房里，心电监护，长鸣。整层楼的灯，全部亮起。'},
    {t:'夜班护士的尖叫刺破楼道。'},
    {blank:1}
  ];},
  choices:[
    {t:'追！不能让他进安全梯！',next:'e2'},
    {t:'回病房！先救她！',next:'e3'},
    {t:'双令齐下：玄医使拦人，我带急救组进病房！',lock:true,
      cond:function(){return F.sealed||F.evidence>=2;},next:'e4'}
  ]
},

e2:{
  end:true,
  lines:function(){return [
    {t:'■■ 结局 · 长鸣 ■■',cls:'badge-bad'},
    {blank:1},
    {t:'江辰冲向走廊尽头。'},
    {t:'白大褂在安全梯门前回过头，笑了一下，很轻。'},
    {t:'三步，两步——顾青被死死按在铁门上，病历夹哗啦啦散了一地。'},
    {t:'「药王集团给的数目，值得吗？」'},
    {t:'「值得。」他不挣扎，「反正，你也来不及了。」'},
    {t:'江辰猛地回头——'},
    {t:'病房门口，急救车的轮子在地上划出长长的尖啸。'},
    {t:'三十分钟后，医生摘下手套，朝他缓缓地摇了摇头。'},
    {t:'凶手在手，药单在手。可监护仪的屏幕，从此只剩一条安静的直线。'},
    {blank:1},
    {t:'—— 坏结局 · 迟到三步 ——',cls:'badge-bad'},
    {t:'已解锁结局 '+seen.size+'/4（共 4 个结局）',cls:'dim'}
  ];},
  choices:[{t:'重启终端 · 重新开始 [R]',restart:true,next:'title'}]
},

e3:{
  end:true,
  lines:function(){return [
    {t:'■■ 结局 · 半枚军牌 ■■',cls:'badge-mid'},
    {blank:1},
    {t:'江辰转身，撞开病房门。'},
    {t:'「急救组——换手！」玄医使的人比夜班护士快了半步，绿色制服涌进病房。'},
    {t:'一次。两次。长鸣断了一下，又续上了。'},
    {t:'心跳回来了。很微弱，但回来了。'},
    {t:'走廊尽头，安全梯的门轻轻合上。顾青和那件白大褂，一起消失在夜里。'},
    {t:'天亮时，转账记录与七张处方摆上案头；林秀琴被带走问话，保温桶摔在地上，汤洒了一地。'},
    {t:'江辰坐在床边，把那半枚军牌放进林晚晚的掌心，替她合上手指。'},
    {t:'「另外半枚的事——」他说，「等我回来讲给你听。」'},
    {blank:1},
    {t:'—— 结局 · 生死各半 ——',cls:'badge-mid'},
    {t:'已解锁结局 '+seen.size+'/4（共 4 个结局）',cls:'dim'}
  ];},
  choices:[{t:'重启终端 · 重新开始 [R]',restart:true,next:'title'}]
},

e4:{
  end:true,
  lines:function(){return [
    {t:'■■ 结局 · 铁归位 ■■',cls:'badge-true'},
    {blank:1},
    {t:'「玄医使——安全梯拦人！急救组，随我进病房！」'},
    {t:'两道命令，同时落下。'},
    {t:'黑衣人像铁闸一样合拢：顾青的手刚碰到门把，就被按在了墙上。'},
    {t:'病房里，北境急救组已经接管——长鸣，只响了四十秒。'},
    {t:'一次电击。两次。'},
    {t:'监护仪的曲线，跳了一下。'},
    {t:'再跳一下。'},
    {t:'像铁上第一次淬出火光。'},
    {t:'走廊那头，顾青被押了过来，白大褂皱成一团：「我只是签字的！钱是药王出的——改嫁、肾源、连她妈的赌债，都是他们安排好的……」'},
    {t:'江辰没有看他。'},
    {t:'他俯下身，握住林晚晚的手，把那半枚军牌贴进她掌心。'},
    {t:'「晚晚，我回来了。」'},
    {t:'「五年前，我为封剑。」'},
    {t:'「从今夜起，这块铁，重新开刃。」'},
    {t:'窗外天色渐亮。地图上，三百家军医院的灯，一盏接一盏亮起。'},
    {blank:1},
    {t:'—— 真结局 · 统帅归位 ——',cls:'badge-true'},
    {t:'已解锁结局 '+seen.size+'/4（共 4 个结局）',cls:'dim'}
  ];},
  choices:[{t:'重启终端 · 重新开始 [R]',restart:true,next:'title'}]
}

};

function renderChoices(list){
  choicesBox.innerHTML='';
  (list||[]).filter(function(c){return !c.cond||c.cond();}).forEach(function(c,i,arr){
    var d=document.createElement('div');
    d.className='opt';
    var key=document.createElement('span');key.className='key';key.textContent='['+(i+1)+'] ';
    d.appendChild(key);
    if(c.lock){var l=document.createElement('span');l.className='lock';l.textContent='[权限] ';d.appendChild(l);}
    var tx=document.createElement('span');tx.textContent=c.t;d.appendChild(tx);
    if(c.restart)d.dataset.restart='1';
    d.addEventListener('click',function(){choose(c);});
    choicesBox.appendChild(d);
  });
}

function choose(c){
  if(c.restart){resetFlags();showNode('title');return;}
  if(c.fx){try{c.fx();}catch(e){}}
  updateStatus();
  showNode(c.next);
}

async function showNode(id){
  var g=++gen;skip=false;curNode=id;
  if(id==='n3'){F.commander=true;if(F.tag==='lost'||F.tag==='hold')F.tag='restored';}
  if(NODES[id].end)seen.add(id);
  choicesBox.innerHTML='';
  screen.innerHTML='';
  updateStatus();
  var lines=(NODES[id].lines||function(){return[];})().filter(Boolean);
  for(var k=0;k<lines.length;k++){
    if(g!==gen)return;
    var ln=lines[k];
    var p=document.createElement('p');
    if(ln.cls)p.className=ln.cls;
    screen.appendChild(p);
    if(ln.blank){p.innerHTML='&nbsp;';}
    else{
      var txt=ln.t;
      for(var i=0;i<txt.length;i++){
        if(g!==gen)return;
        if(!skip)await wait(17);
        p.textContent=txt.slice(0,i+1)+'█';
        screen.scrollTop=screen.scrollHeight;
      }
      p.textContent=txt;
    }
    if(!skip)await wait(150);
    screen.scrollTop=screen.scrollHeight;
  }
  if(g!==gen)return;
  var pr=document.createElement('p');
  pr.innerHTML='<span class="cur">█</span>';
  screen.appendChild(pr);
  screen.scrollTop=screen.scrollHeight;
  renderChoices(NODES[id].choices);
}

function doRestart(){resetFlags();showNode('title');}

screen.addEventListener('click',function(){skip=true;});
document.getElementById('restartBtn').addEventListener('click',doRestart);
document.addEventListener('keydown',function(e){
  if(e.key==='F2'){e.preventDefault();doRestart();return;}
  var opts=choicesBox.children;
  if(e.key>='1'&&e.key<='9'){
    var i=+e.key-1;
    if(opts[i])opts[i].click();
  }else if(e.key==='r'||e.key==='R'){
    for(var j=0;j<opts.length;j++){
      if(opts[j].dataset.restart){opts[j].click();break;}
    }
  }else if(e.key==='Enter'||e.key===' '){
    skip=true;
  }
});

showNode('title');
})();
</script>
</body>
</html>
```