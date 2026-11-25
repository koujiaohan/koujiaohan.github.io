/* 全站共享交互 · 由 build.py 输出，勿手动改 */
(function(){
  // 主题切换（含按钮图标反馈）
  var tb=document.getElementById('themeBtn');
  if(tb) tb.addEventListener('click',function(){
    var cur=document.documentElement.dataset.theme==='dark'?'light':'dark';
    document.documentElement.dataset.theme=cur;
    try{localStorage.setItem('xy-theme',cur)}catch(e){}
    tb.textContent=cur==='dark'?'☀':'◐';
  });
  try{if(document.documentElement.dataset.theme==='dark'&&tb)tb.textContent='☀'}catch(e){}

  // 阅读进度
  var pg=document.getElementById('progress');
  window.addEventListener('scroll',function(){
    var h=document.documentElement.scrollHeight-window.innerHeight;
    if(pg) pg.style.width=(h>0?window.scrollY/h*100:0)+'%';
  },{passive:true});

  // 分类筛选（首页）
  var btns=document.querySelectorAll('#filters .filter-btn');
  var cards=document.querySelectorAll('#grid .card');
  btns.forEach(function(b){b.addEventListener('click',function(){
    btns.forEach(function(x){x.classList.remove('active')});b.classList.add('active');
    var f=b.dataset.filter,n=0;
    cards.forEach(function(c){
      var show=(f==='all'||c.dataset.cat===f);
      c.hidden=!show;if(show)n++;
      if(show){c.classList.remove('in');void c.offsetWidth;c.classList.add('in')}
    });
  })});

  // 进场动画（错峰）
  var io=new IntersectionObserver(function(es){
    es.forEach(function(e){
      if(e.isIntersecting){
        var el=e.target, d=el.dataset.delay||'0';
        el.style.transitionDelay=d+'ms';
        el.classList.add('in');io.unobserve(el);
      }
    });
  },{threshold:.06,rootMargin:'0px 0px -30px 0px'});
  document.querySelectorAll('.reveal').forEach(function(el,i){
    if(el.classList.contains('card')) el.dataset.delay=String((i%2)*70);
    io.observe(el);
  });

  // 数字滚动
  function animate(el){
    var raw=el.dataset.num||el.textContent.trim(), m=String(raw).match(/^(\d+)(.*)$/);
    if(!m)return;var t=+m[1],sfx=m[2],st=null,dur=1100;
    var plus=el.querySelector('.plus');if(plus)sfx='';
    function step(ts){if(!st)st=ts;var k=Math.min((ts-st)/dur,1),e=1-Math.pow(1-k,3);
      el.childNodes[0].nodeValue=String(Math.round(t*e));if(k<1)requestAnimationFrame(step);else if(plus)plus.style.opacity=1;}
    requestAnimationFrame(step);
  }
  var no=new IntersectionObserver(function(es){es.forEach(function(e){
    if(e.isIntersecting){animate(e.target);no.unobserve(e.target)}
  })},{threshold:.5});
  document.querySelectorAll('.stat-num').forEach(function(el){no.observe(el)});

  // 卡片光晕跟随鼠标
  document.querySelectorAll('.card').forEach(function(card){
    card.addEventListener('mousemove',function(e){
      var r=card.getBoundingClientRect();
      card.style.setProperty('--mx',(e.clientX-r.left)+'px');
      card.style.setProperty('--my',(e.clientY-r.top)+'px');
    });
  });

  // 目录当前章节高亮
  var links=[].slice.call(document.querySelectorAll('.toc a'));
  if(links.length){
    var heads=[].slice.call(document.querySelectorAll('.article h2[id]'));
    var ho=new IntersectionObserver(function(es){es.forEach(function(e){
      if(e.isIntersecting){var id=e.target.id;
        links.forEach(function(a){a.classList.toggle('active',a.getAttribute('href')==='#'+id)});
      }
    })},{rootMargin:'-80px 0px -70% 0px'});
    heads.forEach(function(h){ho.observe(h)});
  }
})();
