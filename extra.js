/* Sport, daily quiz and games. Every triple is [O'zbekcha, Русский, English]. */
(()=>{
"use strict";
/* ================= chess engine ================= */
const Chess={
  start:()=>({b:[...'rnbqkbnrpppppppp................................PPPPPPPPRNBQKBNR'],w:true,c:'KQkq',ep:-1}),
  attacked(b,s,byW){
    const r=s>>3,f=s&7,at=(dr,df)=>{const y=r+dr,x=f+df;return y<0||y>7||x<0||x>7?null:b[y*8+x]},is=(p,t)=>p&&p!=='.'&&(p===p.toUpperCase())===byW&&t.includes(p.toLowerCase());
    const pr=byW?1:-1; if(is(at(pr,-1),'p')||is(at(pr,1),'p'))return true;
    for(const[dr,df]of[[1,2],[2,1],[-1,2],[-2,1],[1,-2],[2,-1],[-1,-2],[-2,-1]])if(is(at(dr,df),'n'))return true;
    for(const[dr,df]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]){
      if(is(at(dr,df),'k'))return true;
      for(let i=1;i<8;i++){const p=at(dr*i,df*i);if(p===null)break;if(p!=='.'){if(is(p,dr&&df?'bq':'rq'))return true;break}}
    }
    return false;
  },
  pseudo(g){
    const{b,w}=g,out=[],own=p=>p!=='.'&&(p===p.toUpperCase())===w;
    for(let s=0;s<64;s++){
      const p=b[s];if(!own(p))continue;const t=p.toLowerCase(),r=s>>3,f=s&7;
      const step=(dr,df,slide)=>{for(let i=1;i<8;i++){const y=r+dr*i,x=f+df*i;if(y<0||y>7||x<0||x>7)break;const q=b[y*8+x];if(own(q))break;out.push({f:s,t:y*8+x});if(q!=='.'||!slide)break}};
      if(t==='p'){
        const d=w?-1:1,y=r+d;if(y<0||y>7)continue;
        if(b[y*8+f]==='.'){out.push({f:s,t:y*8+f});if(r===(w?6:1)&&b[(r+2*d)*8+f]==='.')out.push({f:s,t:(r+2*d)*8+f})}
        for(const x of[f-1,f+1])if(x>=0&&x<8){const to=y*8+x;if((b[to]!=='.'&&!own(b[to]))||to===g.ep)out.push({f:s,t:to})}
      }else if(t==='n')for(const[a,c]of[[1,2],[2,1],[-1,2],[-2,1],[1,-2],[2,-1],[-1,-2],[-2,-1]])step(a,c);
      else{
        if(t!=='b')for(const[a,c]of[[1,0],[-1,0],[0,1],[0,-1]])step(a,c,t!=='k');
        if(t!=='r')for(const[a,c]of[[1,1],[1,-1],[-1,1],[-1,-1]])step(a,c,t!=='k');
        if(t==='k'&&s===(w?60:4)&&!Chess.attacked(b,s,!w)){
          const R=w?'R':'r';
          if(g.c.includes(w?'K':'k')&&b[s+1]==='.'&&b[s+2]==='.'&&b[s+3]===R&&!Chess.attacked(b,s+1,!w))out.push({f:s,t:s+2});
          if(g.c.includes(w?'Q':'q')&&b[s-1]==='.'&&b[s-2]==='.'&&b[s-3]==='.'&&b[s-4]===R&&!Chess.attacked(b,s-1,!w))out.push({f:s,t:s-2});
        }
      }
    }
    return out;
  },
  make(g,m){
    const b=g.b.slice(),w=g.w;let p=b[m.f],ep=-1,c=g.c;
    if(p.toLowerCase()==='p'){
      if(m.t===g.ep)b[m.t+(w?8:-8)]='.';
      if(Math.abs(m.t-m.f)===16)ep=(m.t+m.f)/2;
      if(m.t<8||m.t>55)p=w?'Q':'q';
    }
    if(p.toLowerCase()==='k'){
      c=c.replace(w?/[KQ]/g:/[kq]/g,'');
      if(m.t-m.f===2){b[m.f+1]=b[m.f+3];b[m.f+3]='.'}
      if(m.f-m.t===2){b[m.f-1]=b[m.f-4];b[m.f-4]='.'}
    }
    for(const[sq,k]of[[63,'K'],[56,'Q'],[7,'k'],[0,'q']])if(m.f===sq||m.t===sq)c=c.replace(k,'');
    b[m.t]=p;b[m.f]='.';
    return{b,w:!w,c,ep};
  },
  inCheck(g,w=g.w){return Chess.attacked(g.b,g.b.indexOf(w?'K':'k'),!w)},
  moves(g){return Chess.pseudo(g).filter(m=>!Chess.inCheck(Chess.make(g,m),g.w))},
  score(g){ // from the side to move
    const V={p:100,n:310,b:330,r:500,q:900,k:0};let s=0;
    g.b.forEach((p,i)=>{if(p==='.')return;const t=p.toLowerCase(),wh=p!==t,r=i>>3,f=i&7,center=7-Math.abs(3.5-r)-Math.abs(3.5-f);
      let v=V[t]+(t==='n'||t==='b'?center*8:t==='p'?(wh?6-r:r-1)*7+center*2:0);s+=wh?v:-v});
    return g.w?s:-s;
  },
  search(g,d,a,b){
    if(d<=0){ // settle captures so the bot does not grab poisoned pieces
      const st=Chess.score(g);if(st>=b||d<-3)return st;a=Math.max(a,st);
      for(const m of Chess.pseudo(g)){if(g.b[m.t]==='.')continue;const n=Chess.make(g,m);if(Chess.inCheck(n,g.w))continue;const v=-Chess.search(n,d-1,-b,-a);if(v>=b)return v;a=Math.max(a,v)}
      return a;
    }
    const ms=Chess.moves(g);if(!ms.length)return Chess.inCheck(g)?-99999-d:0;
    ms.sort((x,y)=>(g.b[y.t]!=='.')-(g.b[x.t]!=='.'));
    for(const m of ms){const v=-Chess.search(Chess.make(g,m),d-1,-b,-a);if(v>=b)return v;a=Math.max(a,v)}
    return a;
  },
  best(g,d){
    let best=null,bv=-1e9;
    for(const m of Chess.moves(g)){const v=-Chess.search(Chess.make(g,m),d-1,-1e9,-bv+12)+Math.random()*10;if(v>bv){bv=v;best=m}}
    return best;
  },
  result(g){if(!Chess.moves(g).length)return Chess.inCheck(g)?(g.w?'lose':'win'):'draw';return g.b.filter(p=>p!=='.').length===2?'draw':''}
};
/* ================= checkers (Russian / Uzbek shashka) ================= */
const Dama={
  start(){const b=Array(64).fill('.');for(let i=0;i<64;i++)if(((i>>3)+i)%2){if(i<24)b[i]='b';if(i>=40)b[i]='w'}return{b,w:true}},
  moves(g){
    const{b,w}=g,me=w?'w':'b',D=[[1,1],[1,-1],[-1,1],[-1,-1]],caps=[],quiet=[];
    const sq=(y,x)=>y<0||y>7||x<0||x>7?-1:y*8+x,last=y=>y===(w?0:7);
    for(let s=0;s<64;s++){
      if(b[s].toLowerCase()!==me)continue;
      const jump=(at,king,taken,path)=>{
        let more=false;const r=at>>3,f=at&7,free=i=>i>=0&&(b[i]==='.'||i===s);
        for(const[dr,df]of D){
          let i=1;while(king&&free(sq(r+dr*i,f+df*i)))i++;
          const v=sq(r+dr*i,f+df*i);if(v<0||taken.includes(v)||b[v]==='.'||b[v].toLowerCase()===me||v===s)continue;
          for(let j=i+1;;j++){const to=sq(r+dr*j,f+df*j);if(!free(to))break;more=true;jump(to,king||last(to>>3),[...taken,v],[...path,to]);if(!king)break}
        }
        if(!more&&taken.length)caps.push({f:s,t:at,caps:taken,path,king});
      };
      const king=b[s]!==me;jump(s,king,[],[]);
      const r=s>>3,f=s&7;
      for(const[dr,df]of D){if(!king&&dr!==(w?-1:1))continue;for(let i=1;;i++){const to=sq(r+dr*i,f+df*i);if(to<0||b[to]!=='.')break;quiet.push({f:s,t:to,caps:[],king:king||last(to>>3)});if(!king)break}}
    }
    return caps.length?caps:quiet;
  },
  make(g,m){const b=g.b.slice(),p=b[m.f];b[m.f]='.';for(const c of m.caps)b[c]='.';b[m.t]=m.king?p.toUpperCase():p;return{b,w:!g.w}},
  score(g){let s=0;g.b.forEach((p,i)=>{if(p==='.')return;const wh=p.toLowerCase()==='w',r=i>>3,v=p==='W'||p==='B'?300:100+(wh?7-r:r)*5;s+=wh?v:-v});return g.w?s:-s},
  search(g,d,a,b){
    const ms=Dama.moves(g);if(!ms.length)return -99999-d;
    if(d<=0&&(!ms[0].caps.length||d<-4))return Dama.score(g);
    for(const m of ms){const v=-Dama.search(Dama.make(g,m),d-1,-b,-a);if(v>=b)return v;a=Math.max(a,v)}
    return a;
  },
  best(g,d){let best=null,bv=-1e9;for(const m of Dama.moves(g)){const v=-Dama.search(Dama.make(g,m),d-1,-1e9,-bv+8)+Math.random()*6;if(v>bv){bv=v;best=m}}return best},
  result(g){return Dama.moves(g).length?'':g.w?'lose':'win'}
};
if(typeof module!=='undefined'){module.exports={Chess,Dama};return}

/* ================= texts ================= */
const UI={
  sport:["Sport","Спорт","Sport"],quiz:["Viktorina","Викторина","Quiz"],games:["O'yinlar","Игры","Games"],
  s_fb:["⚽ Futbol","⚽ Футбол","⚽ Football"],s_f1:["🏎 F1","🏎 Ф-1","🏎 F1"],s_hk:["🏒 Xokkey","🏒 Хоккей","🏒 Hockey"],s_ot:["🏅 Boshqalar","🏅 Другие","🏅 More sports"],
  table:["Jadval","Таблица","Table"],games_t:["O'yinlar","Матчи","Matches"],facts_t:["Faktlar","Факты","Facts"],news_t:["Xabarlar","Новости","News"],
  team:["Jamoa","Команда","Team"],gp:["O'","И","P"],won:["G'","В","W"],draw_c:["D","Н","D"],lostc:["M","П","L"],gd:["T/N","РМ","GD"],pts:["Ochko","Очки","Pts"],
  races:["Keyingi poygalar","Ближайшие гонки","Next races"],lastrace:["So'nggi poyga","Последняя гонка","Last race"],drivers:["Haydovchilar","Пилоты","Drivers"],teams:["Konstruktorlar","Конструкторы","Constructors"],season:["mavsumi","сезон","season"],
  qday:["Kun savollari","Вопросы дня","Questions of the day"],qres:["Natijangiz","Ваш результат","Your score"],qback:["Ertaga yangi 5 ta savol!","Завтра — 5 новых вопросов!","Five new questions tomorrow!"],next_q:["Keyingi →","Дальше →","Next →"],
  chess:["♞ Shaxmat","♞ Шахматы","♞ Chess"],dama:["⛀ Shashka","⛀ Шашки","⛀ Checkers"],spy:["🕵️ Shpion","🕵️ Шпион","🕵️ Spy"],mafia:["🎭 Mafia","🎭 Мафия","🎭 Mafia"],
  easy:["Oson","Легко","Easy"],mid:["O'rta","Средне","Medium"],hard:["Qiyin","Сложно","Hard"],newg:["Yangi o'yin","Новая игра","New game"],
  you:["Sizning navbatingiz (oqlar)","Ваш ход (белые)","Your move (white)"],think:["Bot o'ylayapti…","Бот думает…","The bot is thinking…"],check:["Shoh!","Шах!","Check!"],
  win:["Siz yutdingiz! 🎉","Вы победили! 🎉","You win! 🎉"],lose:["Bot yutdi","Победил бот","The bot wins"],draw:["Durang","Ничья","Draw"],
  players:["O'yinchilar soni","Число игроков","Number of players"],create:["Xona ochish","Создать комнату","Create a room"],
  share:["📨 Do'stlarga havola yuborish","📨 Отправить ссылку друзьям","📨 Send the link to friends"],copy:["Havolani nusxalash","Скопировать ссылку","Copy the link"],copied:["Nusxalandi","Скопировано","Copied"],
  seat:["O'z raqamingizni tanlang (har kim boshqa raqam, oldindan kelishing)","Выберите свой номер (у каждого свой — договоритесь заранее)","Pick your number (everyone takes a different one)"],
  host:["Boshlovchi (barcha rollar)","Ведущий (все роли)","Host (sees all roles)"],reveal:["Rolni ko'rish","Показать роль","Show my role"],hide:["Yashirish","Скрыть","Hide"],
  isspy:["Siz SHPIONsiz! Joyni toping.","Вы ШПИОН! Угадайте место.","You are the SPY! Guess the place."],place:["Joy","Место","Place"],
  spyrule:["Navbat bilan bir-biringizga savol bering. Shpion joyni bilmaydi. Uni toping!","Задавайте друг другу вопросы по очереди. Шпион не знает места. Найдите его!","Take turns asking each other questions. The spy does not know the place. Find them!"],
  mafrule:["Boshlovchi tunni e'lon qiladi: mafia nishon tanlaydi, shifokor davolaydi, komissar tekshiradi. Kunduzi ovoz beriladi.","Ведущий объявляет ночь: мафия выбирает цель, доктор лечит, комиссар проверяет. Днём — голосование.","The host calls the night: mafia picks a target, the doctor heals, the detective checks. By day everyone votes."],
  r_m:["Mafia","Мафия","Mafia"],r_d:["Shifokor","Доктор","Doctor"],r_k:["Komissar","Комиссар","Detective"],r_c:["Tinch aholi","Мирный житель","Civilian"],
  room:["Xona","Комната","Room"],back:["← O'yinlar","← Игры","← Games"]
};
const PLACES=[["Aeroport","Аэропорт","Airport"],["Maktab","Школа","School"],["Kasalxona","Больница","Hospital"],["Chorsu bozori","Базар Чорсу","Chorsu bazaar"],["Stadion","Стадион","Stadium"],["Kosmik stansiya","Космическая станция","Space station"],["Restoran","Ресторан","Restaurant"],["Muzey","Музей","Museum"],["Metro","Метро","Subway"],["Universitet","Университет","University"],["Kema","Корабль","Ship"],["Kutubxona","Библиотека","Library"],["To'yxona","Тойхона (банкетный зал)","Wedding hall"],["Sirk","Цирк","Circus"],["Bank","Банк","Bank"],["Mehmonxona","Отель","Hotel"],["Formula 1 boksi","Боксы Формулы-1","Formula 1 pit lane"],["Plyaj","Пляж","Beach"],["Poyezd","Поезд","Train"],["Kinostudiya","Киностудия","Film studio"]];
const FACTS={
 fb:[["Angliya Premyer ligasi 1992–93 mavsumidan boshlangan.","Английская Премьер-лига стартовала в сезоне 1992/93.","The Premier League began in the 1992–93 season."],
  ["Premyer liga tarixidagi eng ko'p gol muallifi — Alan Shirer (260 gol).","Лучший бомбардир в истории АПЛ — Алан Ширер (260 голов).","Alan Shearer is the Premier League's record scorer with 260 goals."],
  ["«Arsenal» 2003–04 mavsumini bitta ham mag'lubiyatsiz yakunlagan.","«Арсенал» прошёл сезон 2003/04 без поражений.","Arsenal went through 2003–04 unbeaten."],
  ["«Manchester Siti» 2017–18 mavsumida 100 ochko to'plagan.","«Манчестер Сити» набрал 100 очков в сезоне 2017/18.","Manchester City reached 100 points in 2017–18."],
  ["«Lester» 2016-yilda chempion bo'lgan; mavsum oldidan imkoniyati 5000 ga 1 deb baholangan.","«Лестер» стал чемпионом в 2016-м при ставках 5000 к 1.","Leicester City won the 2016 title after starting at 5000 to 1."],
  ["Abduqodir Husanov — Premyer ligada o'ynagan birinchi o'zbek futbolchisi (2025, «Manchester Siti»).","Абдукодир Хусанов — первый узбекистанец в АПЛ (2025, «Манчестер Сити»).","Abdukodir Khusanov became the first Uzbek in the Premier League (Manchester City, 2025)."]],
 f1:[["Formula 1 jahon chempionati 1950-yilda boshlangan.","Чемпионат мира Формулы-1 проводится с 1950 года.","The Formula 1 World Championship began in 1950."],
  ["Mixael Shumaxer va Lyuis Xemilton 7 martadan chempion bo'lgan.","Михаэль Шумахер и Льюис Хэмилтон — семикратные чемпионы.","Michael Schumacher and Lewis Hamilton each won seven titles."],
  ["Maks Ferstappen 18 yoshda poygada g'olib bo'lgan — bu rekord.","Макс Ферстаппен выиграл гонку в 18 лет — это рекорд.","Max Verstappen won a Grand Prix at 18, a record."],
  ["Eng tez pit-stoplardan biri 2 soniyadan ham qisqa davom etadi.","Самые быстрые пит-стопы длятся меньше 2 секунд.","The fastest pit stops take under two seconds."]],
 hk:[["Xokkey shaybasi o'yindan oldin muzlatiladi — shunda kamroq sakraydi.","Шайбу перед игрой замораживают, чтобы меньше отскакивала.","Pucks are frozen before games so they bounce less."],
  ["Ueyn Gretskining faqat golli uzatmalari soni ham boshqa har qanday o'yinchining jami ochkosidan ko'p.","Одних передач Уэйна Гретцки больше, чем очков у любого другого игрока.","Wayne Gretzky has more assists than any other player has points."],
  ["Aleksandr Ovechkin 2025-yilda Gretskining NHL gol rekordini yangiladi.","В 2025 году Александр Овечкин побил снайперский рекорд Гретцки в НХЛ.","In 2025 Alex Ovechkin broke Gretzky's NHL goal record."],
  ["Maydonda har bir jamoadan odatda 6 o'yinchi bo'ladi.","На льду обычно по 6 игроков от команды.","Each team normally has six players on the ice."]],
 ot:[["O'zbekiston Parij-2024 Olimpiadasida 8 ta oltin medal yutdi.","Узбекистан выиграл 8 золотых медалей на Олимпиаде в Париже-2024.","Uzbekistan won 8 gold medals at the Paris 2024 Olympics."],
  ["O'zbekiston terma jamoasi tarixda ilk bor 2026-yilgi Jahon chempionatiga yo'llanma oldi.","Сборная Узбекистана впервые отобралась на чемпионат мира 2026 года.","Uzbekistan qualified for its first World Cup, in 2026."],
  ["Marafon masofasi — 42,195 km.","Марафонская дистанция — 42,195 км.","A marathon is 42.195 km."]]
};
/* [question, [4 answers, the first one is correct]]; an answer is a string or a triple */
const QUIZ=[
 [["O'zbekiston poytaxti?","Столица Узбекистана?","Capital of Uzbekistan?"],[["Toshkent","Ташкент","Tashkent"],["Samarqand","Самарканд","Samarkand"],["Buxoro","Бухара","Bukhara"],["Xiva","Хива","Khiva"]]],
 [["Quyosh sistemasidagi eng katta sayyora?","Самая большая планета Солнечной системы?","Largest planet in the Solar System?"],[["Yupiter","Юпитер","Jupiter"],["Saturn","Сатурн","Saturn"],["Neptun","Нептун","Neptune"],["Yer","Земля","Earth"]]],
 [["Qur'onda nechta sura bor?","Сколько сур в Коране?","How many surahs are in the Quran?"],["114","110","120","99"]],
 [["Bir Formula 1 jamoasida poygada nechta bolid qatnashadi?","Сколько машин одна команда Ф-1 выставляет на гонку?","How many cars does an F1 team race?"],["2","1","3","4"]],
 [["«Algebra» fanining asoschilaridan biri?","Один из основоположников алгебры?","A founder of algebra?"],[["Al-Xorazmiy","Аль-Хорезми","Al-Khwarizmi"],["Ibn Sino","Ибн Сина","Ibn Sina"],["Ulug'bek","Улугбек","Ulugh Beg"],["Navoiy","Навои","Navoi"]]],
 [["Xokkeyda o'yin nechta davrdan iborat?","Сколько периодов в хоккейном матче?","How many periods are in an ice hockey game?"],["3","2","4","5"]],
 [["Suvning kimyoviy formulasi?","Химическая формула воды?","Chemical formula of water?"],["H₂O","CO₂","O₂","NaCl"]],
 [["Futbolda bir jamoa maydonga necha kishi bilan tushadi?","Сколько футболистов одной команды на поле?","How many players does a football team field?"],["11","10","9","12"]],
 [["Ramazon hijriy taqvimning nechanchi oyi?","Какой по счёту месяц Рамадан?","Ramadan is which month of the Hijri calendar?"],["9","7","10","12"]],
 [["Dunyodagi eng katta okean?","Самый большой океан?","Largest ocean?"],[["Tinch","Тихий","Pacific"],["Atlantika","Атлантический","Atlantic"],["Hind","Индийский","Indian"],["Shimoliy Muz","Северный Ледовитый","Arctic"]]],
 [["Ulug'bek rasadxonasi qaysi shaharda?","В каком городе обсерватория Улугбека?","Ulugh Beg's observatory is in which city?"],[["Samarqand","Самарканд","Samarkand"],["Buxoro","Бухара","Bukhara"],["Xiva","Хива","Khiva"],["Termiz","Термез","Termez"]]],
 [["Olimpiya halqalari nechta?","Сколько олимпийских колец?","How many Olympic rings are there?"],["5","4","6","7"]],
 [["«Xamsa» muallifi (o'zbek tilida)?","Кто написал «Хамсу» на тюркском языке?","Who wrote the Turkic Khamsa?"],[["Alisher Navoiy","Алишер Навои","Alisher Navoi"],["Bobur","Бабур","Babur"],["Mashrab","Машраб","Mashrab"],["Furqat","Фуркат","Furqat"]]],
 [["Yorug'lik Quyoshdan Yerga taxminan qancha vaqtda keladi?","Сколько свет идёт от Солнца до Земли?","How long does sunlight take to reach Earth?"],[["8 daqiqa","8 минут","8 minutes"],["8 soniya","8 секунд","8 seconds"],["1 soat","1 час","1 hour"],["1 kun","1 день","1 day"]]],
 [["Shaxmatda faqat diagonal yuradigan dona?","Какая фигура ходит только по диагонали?","Which chess piece moves only diagonally?"],[["Fil","Слон","Bishop"],["Rux","Ладья","Rook"],["Ot","Конь","Knight"],["Shoh","Король","King"]]],
 [["Premyer ligada nechta jamoa o'ynaydi?","Сколько клубов играет в АПЛ?","How many clubs play in the Premier League?"],["20","18","22","16"]],
 [["Yaponiya poytaxti?","Столица Японии?","Capital of Japan?"],[["Tokio","Токио","Tokyo"],["Kioto","Киото","Kyoto"],["Osaka","Осака","Osaka"],["Seul","Сеул","Seoul"]]],
 [["Bir baytda nechta bit bor?","Сколько бит в байте?","How many bits are in a byte?"],["8","4","16","10"]],
 [["Zakotning odatiy miqdori?","Обычная ставка закята?","The usual rate of zakat?"],["2.5%","5%","10%","1%"]],
 [["Orol dengizi qaysi ikki daryodan suv oladi?","Какие реки питают Аральское море?","Which rivers feed the Aral Sea?"],[["Amudaryo va Sirdaryo","Амударья и Сырдарья","Amu Darya and Syr Darya"],["Zarafshon va Chirchiq","Зеравшан и Чирчик","Zeravshan and Chirchiq"],["Volga va Ural","Волга и Урал","Volga and Ural"],["Nil va Dajla","Нил и Тигр","Nile and Tigris"]]],
 [["Inson tanasidagi eng katta a'zo?","Самый большой орган человека?","Largest organ of the human body?"],[["Teri","Кожа","Skin"],["Jigar","Печень","Liver"],["Miya","Мозг","Brain"],["O'pka","Лёгкие","Lungs"]]],
 [["Monako Gran-prisi qayerda o'tadi?","Где проходит Гран-при Монако?","Where is the Monaco Grand Prix run?"],[["Shahar ko'chalarida","На улицах города","On city streets"],["Cho'lda","В пустыне","In a desert"],["Yopiq arenada","В закрытой арене","In an indoor arena"],["Aerodromda","На аэродроме","On an airfield"]]],
 [["1 kilometr necha metr?","Сколько метров в километре?","How many metres are in a kilometre?"],["1000","100","10000","500"]],
 [["Hajda tavof qaysi bino atrofida qilinadi?","Вокруг чего совершают таваф в хадже?","Tawaf in Hajj is around what?"],[["Ka'ba","Кааба","The Kaaba"],["Masjidi Aqso","Мечеть Аль-Акса","Al-Aqsa Mosque"],["Masjidi Nabaviy","Мечеть Пророка","The Prophet's Mosque"],["Arafot tog'i","Гора Арафат","Mount Arafat"]]],
 [["Dunyodagi eng baland cho'qqi?","Высочайшая вершина мира?","Highest peak in the world?"],[["Everest","Эверест","Everest"],["K2","К2","K2"],["Elbrus","Эльбрус","Elbrus"],["Kilimanjaro","Килиманджаро","Kilimanjaro"]]]
];

window.EXTRA=E=>{
  const {V,A,K,T,P,li,esc,ls,today,once,json,fill,slot,head,chipB,item,safe,wake,render,burst,haptic,toast,pad}=E;
  Object.assign(K.ui,UI);
  let sport='fb', league='eng.1';

  /* ---------- sport ---------- */
  const LG=[['eng.1','Premier League'],['esp.1','La Liga'],['ita.1','Serie A'],['ger.1','Bundesliga'],['fra.1','Ligue 1']];
  const data=()=>once('sport'+Math.floor(Date.now()/6e5),()=>json(`data/sport.json?v=${Math.floor(Date.now()/6e5)}`));
  const live=(path,code)=>once(`live${code}${Math.floor(Date.now()/3e5)}`,()=>{
    const day=k=>{const d=new Date(Date.now()+k*864e5);return `${d.getFullYear()}${pad(d.getMonth()+1)}${pad(d.getDate())}`};
    const back=()=>data().then(d=>d.scores[code]||Promise.reject(new Error('empty')));
    return json(`https://site.api.espn.com/apis/site/v2/sports/${path}/scoreboard?dates=${day(-3)}-${day(4)}`).then(j=>{
      const m=(j.events||[]).map(e=>{const cs=e.competitions[0].competitors,s=x=>cs.find(c=>c.homeAway===x);return{d:e.date,s:e.status.type.state,h:s('home').team.shortDisplayName,a:s('away').team.shortDisplayName,hs:s('home').score,as:s('away').score,c:e.status.displayClock}});
      return m.length?m:back().catch(()=>[]);
    }).catch(back);
  });
  const matches=a=>a.map(m=>{const d=new Date(m.d);return `<div class="oyin osil"><span>${esc(m.h)}</span><b>${m.s==='pre'?`${pad(d.getHours())}:${pad(d.getMinutes())}`:`${esc(m.hs)} : ${esc(m.as)}`}</b><span>${esc(m.a)}</span><small>${m.s==='in'?`<i class="jonli">● LIVE ${esc(m.c)}</i>`:`${d.getDate()} ${P(K.months)[d.getMonth()]}`}</small></div>`}).join('')||`<p class="kut">${T('nomatch')}</p>`;
  const table=(cols,rows)=>`<div style="overflow-x:auto"><table class="jadval"><tr>${cols.map(c=>`<th>${c}</th>`).join('')}</tr>${rows.map(r=>`<tr>${r.map(c=>`<td>${esc(c)}</td>`).join('')}</tr>`).join('')}</table></div>`;
  const facts=k=>head(T('facts_t'))+FACTS[k].map(f=>`<div class="chipta osil" style="padding-left:14px" data-nofilm><p>${esc(P(f))}</p></div>`).join('').replace(/class="chipta/g,'class="quti');
  const sportNews=k=>fill('sp-news',E.news(),n=>(n.sport||[]).filter(x=>x.k===k).slice(0,20).map(item).join('')||`<p class="kut">${T('nonews')}</p>`);
  V.sport=m=>{
    const sub=[['fb',T('s_fb')],['f1',T('s_f1')],['hk',T('s_hk')],['ot',T('s_ot')]];
    let h=`<div class="chiplar">${sub.map(([k,n])=>chipB(k===sport,k,n,'sportsub')).join('')}</div>`;
    if(sport==='fb')h+=`<div class="chiplar">${LG.map(([c,n])=>chipB(c===league,c,n,'league')).join('')}</div>`+head(T('table'))+slot('sp-table')+head(T('games_t'))+slot('sp-games');
    if(sport==='f1')h+=slot('sp-f1');
    if(sport==='hk')h+=head('NHL · '+T('games_t'))+slot('sp-games')+head(T('table'))+slot('sp-table');
    h+=facts(sport)+head(T('news_t'))+slot('sp-news');
    m.innerHTML=h; sportNews(sport);
    const cols=[ '#',T('team'),T('gp'),T('won'),T('draw_c'),T('lostc'),T('gd'),T('pts')];
    if(sport==='fb'){
      fill('sp-games',live('soccer/'+league,league),matches);
      fill('sp-table',data(),d=>{const t=d.tables[league];if(!t||!t.length)return `<p class="kut">${T('offline')}</p>`;return table(cols,t.map((r,i)=>[i+1,r.n,r.p,r.w,r.d,r.l,r.gd,r.pts]))});
    }
    if(sport==='hk'){
      fill('sp-games',live('hockey/nhl','nhl'),matches);
      fill('sp-table',data(),d=>(d.nhl||[]).map(g=>`<h3 style="margin:10px 0 4px">${esc(g.g)}</h3>`+table(['#',T('team'),T('gp'),T('won'),T('lostc'),'OT',T('pts')],g.rows.map((r,i)=>[i+1,r.n,r.p,r.w,r.l,r.ot,r.pts]))).join('')||`<p class="kut">${T('offline')}</p>`);
    }
    if(sport==='f1')fill('sp-f1',data(),d=>{
      const f=d.f1; if(!f)return `<p class="kut">${T('offline')}</p>`;
      const now=new Date().toISOString().slice(0,10), next=f.races.filter(r=>r.date>=now).slice(0,4);
      return (next.length?head(T('races'))+next.map(r=>`<div class="vaqt osil" style="font-size:15px"><span>🏁 ${esc(r.name)}</span><span>${+r.date.slice(8)} ${P(K.months)[+r.date.slice(5,7)-1]}</span></div>`).join(''):'')
       +(f.last?head(T('lastrace'))+`<p class="kut">${esc(f.last.name)}</p>`+table(['#',T('drivers'),T('team'),T('pts')],f.last.rows):'')
       +head(`${T('drivers')} · ${esc(f.season)} ${T('season')}`)+table(['#',T('drivers'),T('team'),T('pts')],f.drivers)
       +head(T('teams'))+table(['#',T('team'),T('pts')],f.teams);
    });
  };
  A.sportsub=e=>{sport=e.dataset.v;render(false)};
  A.league=e=>{league=e.dataset.v;render(false)};

  /* ---------- daily quiz ---------- */
  const rng=seed=>()=>(seed=(seed*48271)%2147483647)/2147483647;
  function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
  const qstate=()=>{const s=ls.get('quiz',{});return s.d===today()?s:{d:today(),a:[],view:0}};
  const daily=()=>[0,1,2,3,4].map(i=>QUIZ[(today()*5+i)%QUIZ.length]);
  V.quiz=m=>{
    const s=qstate(),qs=daily();
    if(s.view>=5){const n=s.a.filter(x=>x===0).length;m.innerHTML=head(T('qday'))+`<div class="quti" style="text-align:center"><span class="meta">${T('qres')}</span><div class="sanoq">${n} / 5</div><div style="font-size:30px">${'⭐'.repeat(n)||'📚'}</div><p class="kut">${T('qback')}</p></div>`;return}
    const [q,opts]=qs[s.view], order=shuffle([0,1,2,3],rng(today()*7+s.view+1)), chosen=s.a[s.view], done=chosen!==undefined;
    m.innerHTML=head(T('qday'))+`<p class="kut">${s.view+1} / 5</p><div class="quti"><h3 style="text-align:center">${esc(P(q))}</h3></div>`+order.map(i=>{const o=opts[i];return `<button class="javob ${done&&i===0?'togri':done&&i===chosen?'xato':''}" data-act="answer" data-v="${i}">${esc(Array.isArray(o)?P(o):o)}</button>`}).join('')+(done?`<p style="text-align:center;margin-top:12px"><button class="tugma" data-act="qnext">${T('next_q')}</button></p>`:'');
  };
  A.answer=e=>{const s=qstate();if(s.a[s.view]!==undefined)return;s.a[s.view]=+e.dataset.v;ls.set('quiz',s);if(+e.dataset.v===0){const r=e.getBoundingClientRect();burst(r.x+r.width/2,r.y+20,40);haptic(true)}else haptic(false);render(false)};
  A.qnext=()=>{const s=qstate();s.view++;ls.set('quiz',s);render(false)};

  /* ---------- games ---------- */
  let game=null, level=2, G=null, sel=-1, moves=[], lastMove=[], busy=false, players=6, room=null, seat=null, shown=false;
  const ICON={k:'♚',q:'♛',r:'♜',b:'♝',n:'♞',p:'♟'};
  const engine=()=>game==='chess'?Chess:Dama;
  function newGame(){G=engine().start();sel=-1;lastMove=[];busy=false;moves=engine().moves(G)}
  function boardHTML(){
    const res=engine().result(G), targets=moves.filter(m=>m.f===sel).map(m=>m.t);
    const cells=G.b.map((p,i)=>{const dark=((i>>3)+i)%2;let piece='';
      if(p!=='.')piece=game==='chess'?`<span class="${p===p.toUpperCase()?'oq':'qora'}">${ICON[p.toLowerCase()]}\uFE0E</span>`:`<span class="tosh ${p.toLowerCase()==='w'?'oqt':'qorat'}">${p===p.toUpperCase()?'♛\uFE0E':''}</span>`;
      return `<button class="katak ${dark?'tq':''} ${i===sel?'sel':''} ${targets.includes(i)?'nishon':''} ${lastMove.includes(i)?'iz':''}" data-act="cell" data-v="${i}">${piece}</button>`}).join('');
    const status=res?T(res):busy?T('think'):(game==='chess'&&Chess.inCheck(G)?T('check')+' ':'')+T('you');
    return `<p class="kut">${status}</p><div class="taxta">${cells}</div>`;
  }
  const paint=()=>{const el=document.getElementById('game');if(el)el.innerHTML=boardHTML()};
  function botTurn(){
    busy=true;paint();const g=G;
    setTimeout(()=>{if(g!==G)return;const eng=engine(),m=eng.best(G,game==='chess'?level:level*2);
      if(m){G=eng.make(G,m);lastMove=[m.f,m.t]}busy=false;moves=eng.moves(G);paint()},250);
  }
  A.cell=e=>{
    const i=+e.dataset.v;if(busy||!G.w||engine().result(G))return;
    const m=moves.find(x=>x.f===sel&&x.t===i);
    if(m){G=engine().make(G,m);lastMove=[m.f,m.t];sel=-1;haptic(false);if(engine().result(G)){paint();if(engine().result(G)==='win'){burst(innerWidth/2,innerHeight/2,90);haptic(true)}return}return botTurn()}
    sel=moves.some(x=>x.f===i)?i:-1;paint();
  };
  const roomURL=()=>`${location.origin}${location.pathname}?room=${room.game}-${room.n}-${room.code}`;
  function roles(){
    const r=rng(room.code*13+room.n), order=shuffle([...Array(room.n).keys()],r);
    if(room.game==='spy'){const place=Math.floor(r()*PLACES.length);return{list:order.reduce((a,s,i)=>(a[s]=i?'place':'spy',a),[]),place}}
    const m=Math.max(1,Math.floor(room.n/4)), deck=[...Array(m).fill('m'),'d','k',...Array(room.n-m-2).fill('c')];
    return{list:order.reduce((a,s,i)=>(a[s]=deck[i],a),[])};
  }
  const roleText=(x,place)=>x==='spy'?T('isspy'):x==='place'?`${T('place')}: ${P(PLACES[place])}`:T('r_'+x);
  function roomHTML(){
    const R=roles(), nums=[...Array(room.n).keys()];
    let h=`<p class="kut">${T(room.game)} · ${T('room')} ${room.code} · ${room.n} 👥</p><div class="quti" style="text-align:center"><button class="tugma" data-act="share">${T('share')}</button> <button class="tugma" data-act="copylink">${T('copy')}</button><p class="kut">${T(room.game==='spy'?'spyrule':'mafrule')}</p></div><p class="meta">${T('seat')}</p><div class="chiplar" style="flex-wrap:wrap">${nums.map(i=>chipB(seat===i,i,i+1,'seat')).join('')}${room.game==='mafia'?chipB(seat==='host','host',T('host'),'seat'):''}</div>`;
    if(seat!==null){
      h+=`<div class="quti" style="text-align:center">`+(shown?(seat==='host'?R.list.map((x,i)=>`<p>${i+1}. ${roleText(x)}</p>`).join(''):`<div class="katta">${esc(roleText(R.list[seat],R.place))}</div>`):'<div style="font-size:54px">🂠</div>')+`<p><button class="tugma" data-act="reveal">${T(shown?'hide':'reveal')}</button></p></div>`;
    }
    return h;
  }
  V.games=m=>{
    const menu=`<div class="chiplar">${['chess','dama','spy','mafia'].map(k=>chipB(k===game,k,T(k),'game')).join('')}</div>`;
    let h=head(T('games'))+menu;
    if(game==='chess'||game==='dama')h+=`<div class="chiplar">${[['easy',1],['mid',2],['hard',3]].map(([k,v])=>chipB(v===level,v,T(k),'level')).join('')}<button class="tugma" data-act="newgame">↻ ${T('newg')}</button></div><div id="game">${boardHTML()}</div>`;
    else if(room&&room.game===game)h+=roomHTML()+`<p style="text-align:center"><button class="tugma" data-act="newroom">${T('newg')}</button></p>`;
    else if(game)h+=`<div class="quti" style="text-align:center"><p class="kut">${T(game==='spy'?'spyrule':'mafrule')}</p><span class="meta">${T('players')}</span><p class="katta"><button class="tugma" data-act="count" data-v="-1">−</button> ${players} <button class="tugma" data-act="count" data-v="1">+</button></p><button class="tugma" data-act="create">${T('create')}</button></div>`;
    m.innerHTML=h;
  };
  A.game=e=>{const k=e.dataset.v;if(k!==game){game=k;if(k==='chess'||k==='dama')newGame()}render(false)};
  A.level=e=>{level=+e.dataset.v;newGame();render(false)};
  A.newgame=()=>{newGame();render(false)};
  A.count=e=>{players=Math.min(16,Math.max(game==='spy'?3:5,players+ +e.dataset.v));render(false)};
  A.create=()=>{players=Math.max(game==='spy'?3:5,players);room={game,n:players,code:1000+Math.floor(Math.random()*9000)};seat=null;shown=false;render(false)};
  A.newroom=()=>{room=null;render(false)};
  A.seat=e=>{seat=e.dataset.v==='host'?'host':+e.dataset.v;shown=false;render(false)};
  A.reveal=()=>{shown=!shown;render(false)};
  A.share=()=>{const u=`https://t.me/share/url?url=${encodeURIComponent(roomURL())}&text=${encodeURIComponent(T(room.game))}`,w=window.Telegram&&window.Telegram.WebApp;if(w&&w.initData&&w.openTelegramLink)w.openTelegramLink(u);else A.link({dataset:{u}})};
  A.copylink=()=>{navigator.clipboard?.writeText(roomURL()).then(()=>toast(T('copied'))).catch(()=>toast(roomURL()))};

  // opened from a friend's invitation
  const inv=/^(spy|mafia)-(\d{1,2})-(\d{4})$/.exec(new URLSearchParams(location.search).get('room')||'');
  if(inv&&+inv[2]>=3&&+inv[2]<=16&&(inv[1]==='spy'||+inv[2]>=5)){game=inv[1];room={game,n:+inv[2],code:+inv[3]};E.open('games')}
};
})();
