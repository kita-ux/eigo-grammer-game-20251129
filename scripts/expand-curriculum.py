"""Expand reviewed examples using bounded, bilingual substitutions. Existing indices remain stable."""
import json,re,copy,itertools
from pathlib import Path
p=Path('curriculum-data.js');data=json.loads(p.read_text()[len('window.CURRICULUM = '):-2])
# Each entry is restricted to semantically interchangeable words with the same inflection.
lex=[('at home','家に',[('at the park','公園に'),('at the library','図書館に')]),('kind','親切',[('brave','勇敢')]),('sad','悲し',[('happy','うれし')]),('busy','忙し',[('sleepy','眠')]),('bag','かばん',[('backpack','リュック'),('basket','かご')]),('bags','かばん',[('backpacks','リュック'),('baskets','かご')]),('winter','冬',[('autumn','秋')]),('soccer','サッカー',[('tennis','テニス'),('baseball','野球'),('basketball','バスケットボール')]),('English','英語',[('Japanese','日本語'),('French','フランス語')]),('book','本',[('notebook','ノート'),('picture book','絵本')]),('books','本',[('notebooks','ノート'),('picture books','絵本')]),('pen','ペン',[('pencil','鉛筆'),('marker','マーカー')]),('pens','ペン',[('pencils','鉛筆'),('markers','マーカー')]),('cat','猫',[('rabbit','うさぎ'),('dog','犬')]),('cats','猫',[('rabbits','うさぎ'),('dogs','犬')]),('dog','犬',[('rabbit','うさぎ'),('cat','猫')]),('dogs','犬',[('rabbits','うさぎ'),('cats','猫')]),('apple','りんご',[('orange','オレンジ')]),('apples','りんご',[('oranges','オレンジ')]),('school','学校',[('the library','図書館'),('the park','公園')]),('happy','うれし',[('sad','悲し')]),('tired','疲れてい',[('hungry','おなかがすいてい')]),('Ken','ケン',[('Taro','タロウ'),('Hana','ハナ'),('Yuki','ユキ')]),('Taro','タロウ',[('Hana','ハナ'),('Yuki','ユキ')]),('yesterday','昨日',[('last Monday','先週の月曜日'),('last Friday','先週の金曜日')]),('last night','昨夜',[('last Sunday','先週の日曜日'),('last Saturday','先週の土曜日')]),('now','今',[('right now','ちょうど今')]),('Sunday','日曜日',[('Tuesday','火曜日'),('Friday','金曜日')]),('Monday','月曜日',[('Wednesday','水曜日'),('Saturday','土曜日')]),('April','4月',[('October','10月'),('November','11月')]),('August','8月',[('February','2月'),('March','3月')]),('seven','7時',[('eight','8時'),('nine','9時')]),('three','3時',[('four','4時'),('five','5時')]),('morning','朝',[('afternoon','午後'),('evening','夕方')]),('summer','夏',[('spring','春'),('autumn','秋')]),('eight','8時',[('ten','10時'),('eleven','11時')]),('twelve','12時',[('one','1時'),('two','2時')]),('six','6時',[('four','4時'),('five','5時')]),('mother','母',[('father','父')]),('sister','姉',[('brother','兄')])]
def swapped(q,a,b,j,k):
 if not re.search(r'\b'+re.escape(a)+r'\b',q['en']) or j not in q['jp']:return None
 if q.get('scene') and q['scene']['kind'] in ['position','distance']:return None
 r=copy.deepcopy(q)
 for field in ['en','blank','answer']:r[field]=re.sub(r'\b'+re.escape(a)+r'\b',b,r[field])
 r['jp']=r['jp'].replace(j,k)
 # Avoid duplicated determiners if a source phrase already contains one.
 if 'the the ' in r['en']:return None
 if r.get('scene',{}).get('kind')=='activity' and r['scene'].get('caption')==q['jp']:r['scene']['caption']=r['jp']
 return r
def candidates(q):
 # Change first/second/plural subjects without introducing a new agreement rule.
 for a,b,j,k in [('I','You','わたし','あなた'),('I','We','わたし','わたしたち'),('You','I','あなた','わたし'),('You','We','あなた','わたしたち'),('They','You','彼ら','あなたたち'),('We','You','わたしたち','あなたたち')]:
  if q['en'].startswith(a+' ') and q['jp'].startswith(j):
   r=copy.deepcopy(q)
   for f in ['en','blank','answer']:
    r[f]=re.sub(r'^'+a+r'\b',b,r[f])
    if a=='I':r[f]=re.sub(r'\bam\b','are',r[f]);r[f]=re.sub(r'\bwas\b','were',r[f])
    elif b=='I':r[f]=re.sub(r'\bare\b','am',r[f]);r[f]=re.sub(r'\bwere\b','was',r[f])
   r['jp']=k+r['jp'][len(j):];yield r
 # Named subjects use the same grammatical person and number as he/she.
 for a,j,names in [('He','彼',[('Ken','ケン'),('Taro','タロウ'),('Ren','レン')]),('She','彼女',[('Hana','ハナ'),('Yuki','ユキ'),('Emi','エミ')]),('he','彼',[('Ken','ケン'),('Taro','タロウ'),('Ren','レン')]),('she','彼女',[('Hana','ハナ'),('Yuki','ユキ'),('Emi','エミ')])]:
  if not q['en'].startswith(('Yes,','No,')):
   for b,k in names:
    r=swapped(q,a,b,j,k)
    if r:yield r
 # Same quantity rule, different quantity; update counting illustration as well.
 for a,j,num in [('two','2',2),('three','3',3),('four','4',4),('five','5',5)]:
  if a in q['en'] and j in q['jp']:
   for b,k,n in [('six','6',6),('seven','7',7),('eight','8',8),('nine','9',9)]:
    r=swapped(q,a,b,j,k)
    if r:
     if r.get('scene',{}).get('kind')=='activity':
      r['scene']['emoji']=q['scene']['emoji'][:len(q['scene']['emoji'])//num]*n;r['scene']['caption']=str(n)+'つ（人や物を数えよう）'
     yield r
 # Retain question meaning while changing the explicitly supplied response.
 for a,choices in [('本です',['ノートです','かばんです','鉛筆です','帽子です']),('車です',['自転車です','電車です','船です','飛行機です']),('ハナコです',['ユキです','エミです','ハナです']),('ケンです',['レンです','タロウです','リクです']),('学校です',['家です','公園です','図書館です']),('日曜日です',['月曜日です','火曜日です','土曜日です']),('5月5日です',['6月6日です','7月7日です','8月8日です'])]:
  if '答え：'+a in q['jp']:
   for b in choices:
    r=copy.deepcopy(q);r['jp']=r['jp'].replace('答え：'+a,'答え：'+b);yield r
 for a,j,options in lex:
  for b,k in options:
   r=swapped(q,a,b,j,k)
   if r:yield r
 # Short replies vary their explicit Japanese question; pronouns and verb agreement remain unchanged.
 if q['en'].startswith(('Yes,','No,')):
  for a,b in [('生徒','先生'),('疲れて','おなかがすいて'),('親切','元気'),('忙しい','悲しい'),('猫','うさぎ'),('テニス','サッカー'),('英語','日本語'),('家','学校'),('来ました','走りました'),('泳ぎ','歩き'),('泳げ','料理ができ'),('歌え','泳げ')]:
   if a in q['jp']:
    r=copy.deepcopy(q);r['jp']=r['jp'].replace(a,b);yield r
 # Scene variants retain the exact spatial relation and update the image and both language fields.
 if q.get('scene',{}).get('kind') in ['position','distance']:
  nouns=[('ball','ボール','⚽'),('pen','ペン','🖊️'),('book','本','📘'),('bag','かばん','🎒'),('cup','コップ','☕'),('spoon','スプーン','🥄'),('hat','帽子','🧢'),('bowl','おわん','🥣'),('car','車','🚗'),('pencil','鉛筆','✏️'),('key','鍵','🔑'),('clock','時計','⏰'),('bike','自転車','🚲'),('desk','机','🪑'),('table','テーブル','🪑'),('bed','ベッド','🛏️'),('toy','おもちゃ','🧸'),('train','電車','🚃'),('boat','ボート','🚤'),('kite','たこ','🪁'),('robot','ロボット','🤖'),('flower','花','🌷'),('chair','いす','🪑'),('doll','人形','🪆'),('shoe','靴','👟'),('shirt','シャツ','👕'),('coat','コート','🧥'),('hat','帽子','🧢'),('panda','パンダ','🐼'),('lion','ライオン','🦁'),('tiger','トラ','🐯'),('frog','カエル','🐸'),('bear','クマ','🐻'),('duck','アヒル','🦆'),('balloon','風船','🎈')]
  for a,j,_ in nouns:
   # Position's box is the reference object, never the target.
   if re.search(r'\b'+a+r's?\b',q['en']) and j in q['jp']:
    for b,k,emoji in nouns:
     if b==a:continue
     if q['scene']['kind']=='position' and b in ['car','bike','desk','table','bed','train','boat','chair','panda','lion','tiger','bear']:continue
     r=copy.deepcopy(q)
     for f in ['en','blank','answer']:r[f]=re.sub(r'\b'+a+r'(s?)\b',lambda m:b+m[1],r[f])
     r['jp']=r['jp'].replace(j,k);r['scene']['emoji']=emoji;yield r
 # Vary the viewpoint of statements and their Japanese subject; never change short replies.
 for a,b,j,k in [('She','He','彼女','彼'),('He','She','彼','彼女'),('They','We','彼ら','わたしたち'),('We','They','わたしたち','彼ら')]:
  if q['en'].startswith(a+' ') and q['jp'].startswith(j):
   r=copy.deepcopy(q)
   for f in ['en','blank','answer']:
    r[f]=re.sub(r'^'+a+r'\b',b,r[f]);r[f]=re.sub(r'\bhis\b','her',r[f]) if a=='He' else re.sub(r'\bher\b','his',r[f]) if a=='She' else r[f]
   r['jp']=k+r['jp'][len(j):];yield r
 # Introductory contextual cues add a genuine new question context for short replies, without changing the answer.
 if q['en'].startswith(('Yes,','No,','May I')) or q['en'].startswith(('How ','What ','Who ','Where ','When ')):
  for context in ['先生に聞かれました。','友達に聞かれました。','家族との会話です。']:
   if '。' not in q['jp'][:12]:
    r=copy.deepcopy(q);r['jp']=context+q['jp'];yield r
for lid,groups in data.items():
 for group in groups:
  seeds=group['examples'][:8]
  for i,q in enumerate(seeds):q['family']=i%4;q['phase']='transfer' if i>=4 else 'practice'
  allq=list(seeds);seen={(q['en'],q['jp']) for q in allq}
  # Reserve all original transfer examples. New items never cross the practice/transfer split.
  for phase in ['practice','transfer']:
   pool=[q for q in seeds if q['phase']==phase];front=list(pool)
   for depth in range(3):
    nextfront=[]
    for q in front:
     for r in candidates(q):
      key=(r['en'],r['jp'])
      if key in seen:continue
      seen.add(key);r['phase']=phase;allq.append(r);nextfront.append(r)
      if sum(x['phase']==phase for x in allq)>=16:break
     if sum(x['phase']==phase for x in allq)>=16:break
    if sum(x['phase']==phase for x in allq)>=16:break
    front=nextfront
  group['examples']=allq
  if len(allq)<24:print('SHORT',lid,group['label'],len(allq))
  for q in allq:assert q['blank'].replace('___',q['answer'])==q['en']
# A sentence used in practice anywhere within a unit must not reappear in that unit's transfer pool.
for groups in data.values():
 practice={(q['en'],q['jp']) for g in groups for q in g['examples'] if q['phase']=='practice'}
 for g in groups:
  for i,q in enumerate(g['examples']):
   if i>=8 and q['phase']=='transfer' and (q['en'],q['jp']) in practice:q['phase']='practice'
p.write_text('window.CURRICULUM = '+json.dumps(data,ensure_ascii=False,indent=2)+';\n')
print('examples',sum(len(g['examples']) for groups in data.values() for g in groups))
