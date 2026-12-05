// Words from the lessons and interface containing kanji taught after grade four.
// Whole words take precedence over stems so that, for example, 過去 and 過ごす differ.
const lessonReadings = Object.fromEntries(`
一覧 いちらん
現 げん
一生懸命 いっしょうけんめい
一般動詞 いっぱんどうし
一般 いっぱん
丁寧 ていねい
不規則 ふきそく
規則 きそく
並 なら
中断 ちゅうだん
人工衛星 じんこうえいせい
代名詞 だいめいし
任意 にんい
何個 なんこ
何冊 なんさつ
保存済 ほぞんず
保存 ほぞん
修正 しゅうせい
個 こ
忙 いそが
項目 こうもく
内容 ないよう
冊 さつ
正解 せいかい
制限 せいげん
前置詞 ぜんちし
助動詞 じょどうし
勇敢 ゆうかん
動詞 どうし
匹 ひき
名詞 めいし
否定 ひてい
含 ふく
図鑑 ずかん
帰宅 きたく
映画 えいが
基本 きほん
報酬 ほうしゅう
増 ふ
変更 へんこう
大丈夫 だいじょうぶ
女性 じょせい
妖精 ようせい
始祖鳥 しそちょう
子供 こども
宇宙 うちゅう
対応 たいおう
尋 たず
帽子 ぼうし
座 すわ
彗星 すいせい
役割 やくわり
彼女 かのじょ
彼 かれ
応答 おうとう
恐竜 きょうりゅう
戻 もど
押 お
挑戦 ちょうせん
探査車 たんさしゃ
探 さが
新幹線 しんかんせん
旧 きゅう
疲 つか
猫 ねこ
時刻 じこく
普段 ふだん
替 か
未収集 みしゅうしゅう
机 つくえ
構文 こうぶん
見比 みくら
比 くら
洗 あら
消防車 しょうぼうしゃ
混 ま
渦巻銀河 うずまきぎんが
準備 じゅんび
潜水艇 せんすいてい
状態 じょうたい
獲得 かくとく
現在 げんざい
理解 りかい
男性 だんせい
異 こと
疑問詞 ぎもんし
疑問 ぎもん
眠 ねむ
確実 かくじつ
確率 かくりつ
確認 かくにん
確 たし
私 わたし
穴埋 あなう
窓 まど
継 つ
綴 つづ
総復習 そうふくしゅう
繰 く
義務 ぎむ
習慣 しゅうかん
翼 つばさ
能力 のうりょく
蒸気機関車 じょうききかんしゃ
複雑 ふくざつ
複数 ふくすう
複 ふく
解 と
訪 おとず
許可 きょか
詳細 しょうさい
誕生日 たんじょうび
誰 だれ
質問 しつもん
超音速旅客機 ちょうおんそくりょかくき
距離 きょり
込 こ
遅れ おくれ
遅 おそ
過去 かこ
過 す
違 ちが
選択肢 せんたくし
選択 せんたく
重複 ちょうふく
鉛筆 えんぴつ
鍵 かぎ
間違 まちが
難易度 なんいど
靴 くつ
飼 か
麒麟 きりん
龍 りゅう
`.trim().split('\n').map(line => line.split(' ')));
const readingPattern = new RegExp(Object.keys(lessonReadings).sort((a,b) => b.length-a.length).join('|'), 'g');

function readingText(text, plain = false) {
    if (typeof text !== 'string') return text;
    const parts = [];
    let end = 0;
    for (const match of text.matchAll(readingPattern)) {
        const word = match[0];
        let kana = lessonReadings[word];
        if (word === '匹') {
            const number = text[match.index - 1];
            if ('168'.includes(number)) kana = 'ぴき';
            if (number === '3') kana = 'びき';
        }
        parts.push(text.slice(end, match.index));
        parts.push(plain ? kana : React.createElement('ruby', {key:match.index}, word,
            React.createElement('rt', {'aria-hidden':true}, kana)));
        end = match.index + word.length;
    }
    if (!end) return text;
    parts.push(text.slice(end));
    return plain ? parts.join('') : parts;
}

// Format only visible text children. Props, input values and grading data stay plain.
function lessonElement(type, props, ...children) {
    if (typeof type === 'string') {
        if (type === 'button' && !props?.['aria-label'] && children.every(child => typeof child === 'string' || typeof child === 'number')) {
            props = {...props, 'aria-label': children.join('')};
        }
        children = children.map(child => readingText(child, type === 'option'));
    }
    return React.createElement(type, props, ...children);
}
