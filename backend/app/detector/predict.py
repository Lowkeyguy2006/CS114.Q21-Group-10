import pickle
import os
import re
import urllib.request
import numpy as np
from collections import Counter

# Thử import nltk và các packages
import nltk
from nltk.corpus import stopwords, wordnet
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk import pos_tag

# Thử import vaderSentiment
try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    HAS_VADER = True
except ImportError:
    HAS_VADER = False

# Tải các gói NLTK (tự động bỏ qua nếu đã có)
for pkg in ['punkt', 'punkt_tab', 'stopwords', 'wordnet', 'averaged_perceptron_tagger', 'omw-1.4', 'averaged_perceptron_tagger_eng']:
    try:
        nltk.data.find(f'tokenizers/{pkg}')
    except LookupError:
        nltk.download(pkg, quiet=True)
    try:
        nltk.data.find(f'corpora/{pkg}')
    except LookupError:
        nltk.download(pkg, quiet=True)
    try:
        nltk.data.find(f'taggers/{pkg}')
    except LookupError:
        nltk.download(pkg, quiet=True)

# 1. Cấu hình Đường dẫn & Load file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEIGHTS_DIR = os.path.join(BASE_DIR, "weights")

PIPELINE_PATH = os.path.join(WEIGHTS_DIR, "depression_pipeline.pkl")
TFIDF_PATH = os.path.join(WEIGHTS_DIR, "tfidf.pkl")
SCALER_PATH = os.path.join(WEIGHTS_DIR, "scaler.pkl")
MODEL_PARAMS_PATH = os.path.join(WEIGHTS_DIR, "model_params.pkl")

tfidf, scaler, svm_params, pipeline = None, None, None, None

if os.path.exists(TFIDF_PATH) and os.path.exists(SCALER_PATH) and os.path.exists(MODEL_PARAMS_PATH):
    with open(TFIDF_PATH, 'rb') as f: tfidf = pickle.load(f)
    with open(SCALER_PATH, 'rb') as f: scaler = pickle.load(f)
    with open(MODEL_PARAMS_PATH, 'rb') as f: 
        svm_params = pickle.load(f).get('SVM')
elif os.path.exists(PIPELINE_PATH):
    with open(PIPELINE_PATH, 'rb') as f: pipeline = pickle.load(f)

# 2. Tải NRC Lexicon
NRC_PATH = os.path.join(WEIGHTS_DIR, 'nrc_lexicon.txt')
if not os.path.exists(NRC_PATH):
    print("Downloading NRC Lexicon...")
    url = 'https://raw.githubusercontent.com/dinbav/LeXmo/master/NRC-Emotion-Lexicon-Wordlevel-v0.92.txt'
    try:
        urllib.request.urlretrieve(url, NRC_PATH)
    except Exception as e:
        print("Could not download NRC lexicon:", e)

nrc = {}
if os.path.exists(NRC_PATH):
    with open(NRC_PATH, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split('\t')
            if len(parts) != 3: continue
            word, emotion, val = parts
            if int(val) == 1:
                nrc.setdefault(word, set()).add(emotion)

# 3. Định nghĩa Từ điển & Biến cấu trúc
NRC_EMOTIONS = ['anger','anticipation','disgust','fear','joy',
                'negative','positive','sadness','surprise','trust']

STRUCT_COLS = ['text_len','word_count','sent_count',
               'avg_word_len','exclaim_count','question_count','liwc_first_person']
FIRST_PERSON = {'i','me','my','myself','mine','im','ive','id','ill'}

stop_words = set(stopwords.words('english'))
KEEP_WORDS = {'not','no','nor','never','neither','nothing',
              'nobody','without','hardly','barely','scarcely'}
stop_words -= KEEP_WORDS

SLANG_DICT = {
    "ain't": "am not", "aren't": "are not", "can't": "cannot", "can't've": "cannot have",
    "'cause": "because", "could've": "could have", "couldn't": "could not", "couldn't've": "could not have",
    "didn't": "did not", "doesn't": "does not", "don't": "do not", "hadn't": "had not",
    "hadn't've": "had not have", "hasn't": "has not", "haven't": "have not", "he'd": "he would",
    "he'd've": "he would have", "he'll": "he will", "he'll've": "he will have", "he's": "he is",
    "how'd": "how did", "how'd'y": "how do you", "how'll": "how will", "how's": "how is",
    "i'd": "i would", "i'd've": "i would have", "i'll": "i will", "i'll've": "i will have",
    "i'm": "i am", "i've": "i have", "isn't": "is not", "it'd": "it had", "it'd've": "it would have",
    "it'll": "it will", "it'll've": "it will have", "it's": "it is", "let's": "let us",
    "ma'am": "madam", "mayn't": "may not", "might've": "might have", "mightn't": "might not",
    "mightn't've": "might not have", "must've": "must have", "mustn't": "must not", "mustn't've": "must not have",
    "needn't": "need not", "needn't've": "need not have", "o'clock": "of the clock", "oughtn't": "ought not",
    "oughtn't've": "ought not have", "shan't": "shall not", "sha'n't": "shall not", "shan't've": "shall not have",
    "she'd": "she would", "she'd've": "she would have", "she'll": "she will", "she'll've": "she will have",
    "she's": "she is", "should've": "should have", "shouldn't": "should not", "shouldn't've": "should not have",
    "so've": "so have", "so's": "so is", "that'd": "that would", "that'd've": "that would have",
    "that's": "that is", "there'd": "there had", "there'd've": "there would have", "there's": "there is",
    "these's": "these is", "they'd": "they would", "they'd've": "they would have", "they'll": "they will",
    "they'll've": "they will have", "they're": "they are", "they've": "they have", "to've": "to have",
    "wasn't": "was not", "we'd": "we had", "we'd've": "we would have", "we'll": "we will",
    "we'll've": "we will have", "we're": "we are", "we've": "we have", "weren't": "were not",
    "what'll": "what will", "what'll've": "what will have", "what're": "what are", "what's": "what is",
    "what've": "what have", "when's": "when is", "when've": "when have", "where'd": "where did",
    "where's": "where is", "where've": "where have", "who'll": "who will", "who'll've": "who will have",
    "who's": "who is", "who've": "who have", "why's": "why is", "why've": "why have",
    "will've": "will have", "won't": "will not", "won't've": "will not have", "would've": "would have",
    "wouldn't": "would not", "wouldn't've": "would not have", "y'all": "you all", "y'all'd": "you all would",
    "y'all'd've": "you all would have", "y'all're": "you all are", "y'all've": "you all have",
    "you'd": "you had", "you'd've": "you would have", "you'll": "you will", "you'll've": "you will have",
    "you're": "you are", "you've": "you have",
    'idk': 'i do not know', 'idc': 'i do not care', 'tbh': 'to be honest', 'ngl': 'not going to lie',
    'imo': 'in my opinion', 'smh': 'shaking my head', 'istg': 'i swear to god', 'frfr': 'for real',
    'nvm': 'never mind', 'pls': 'please', 'plz': 'please', 'rn': 'right now', 'atm': 'at the moment',
    'tmrw': 'tomorrow', 'til': 'until', 'bc': 'because', 'cuz': 'because', 'tho': 'though',
    'thru': 'through', 'b4': 'before', 'af': 'extremely', 'im': 'i am', 'ive': 'i have',
    'id': 'i would', 'dont': 'do not', 'wont': 'will not', 'isnt': 'is not', 'arent': 'are not',
    'wasnt': 'was not', 'wouldnt': 'would not', 'shouldnt': 'should not', 'couldnt': 'could not',
    'didnt': 'did not', 'havent': 'have not', 'hasnt': 'has not', 'hadnt': 'had not',
    'u': 'you', 'ur': 'your', 'r': 'are', 'wanna': 'want to', 'gonna': 'going to',
    'gotta': 'got to', 'kinda': 'kind of', 'sorta': 'sort of', 'outta': 'out of',
    'lemme': 'let me', 'gimme': 'give me', 'dunno': 'do not know', 'kms': 'kill myself',
    'kys': 'kill yourself', 'kmd': 'kill me dead', 'sh': 'self harm', 'mh': 'mental health',
    'anx': 'anxiety', 'dep': 'depressed', 'depressy': 'depressed', 'ded': 'dead',
    'ed': 'eating disorder', 'ana': 'anorexia', 'mia': 'bulimia', 'lol': '', 'lmao': '',
    'lmfao': '', 'omg': '', 'omfg': '', 'wtf': '', 'lmk': '', 'gg': '', 'brb': '', 'gtg': ''
}

lemmatizer = WordNetLemmatizer()

# 4. Các hàm Tiền xử lý
def expand_contractions(text):
    pairs = [
        (r"won't", 'will not'), (r"can't", 'cannot'), (r"n't\b", ' not'), (r"'re\b", ' are'),
        (r"'ve\b", ' have'), (r"'ll\b", ' will'), (r"'d\b", ' would'), (r"'m\b", ' am'),
        (r"it's\b", 'it is'), (r"that's\b", 'that is'), (r"there's\b",'there is'),
    ]
    for pat, rep in pairs: text = re.sub(pat, rep, text, flags=re.IGNORECASE)
    return text

def get_wordnet_pos(tag):
    if tag.startswith('J'): return wordnet.ADJ
    if tag.startswith('V'): return wordnet.VERB
    if tag.startswith('R'): return wordnet.ADV
    return wordnet.NOUN

def limit_repeat(tokens, max_rep=3):
    counts = Counter()
    result = []
    for t in tokens:
        if counts[t] < max_rep: result.append(t); counts[t] += 1
    return result

def preprocess(text):
    if not isinstance(text, str): return ''
    text = re.sub(r'&amp;|&lt;|&gt;|&quot;|&#39;', ' ', text)
    text = re.sub(r'^>.*$', ' ', text, flags=re.MULTILINE)
    text = re.sub(r'\*{1,2}(.+?)\*{1,2}', r'\1', text)
    text = re.sub(r'~~(.+?)~~', r'\1', text)
    text = re.sub(r'(?i)^edit\s*\d*\s*:', ' ', text, flags=re.MULTILINE)
    text = re.sub(r'(?i)^update\s*:', ' ', text, flags=re.MULTILINE)
    text = re.sub(r'http\S+|www\S+', '', text)
    text = re.sub(r'@\w+|#\w+', '', text)
    text = expand_contractions(text)
    text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
    text = text.lower()
    
    text = re.sub(r'(.)\1{2,}', r'\1\1', text)
    words = text.split()
    words = [w for raw in words for w in SLANG_DICT.get(raw, raw).split()]
    text = ' '.join(words)
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    tokens = word_tokenize(text)
    tokens = [w for w in tokens if w not in stop_words and 1 < len(w) < 20]
    tokens = limit_repeat(tokens, max_rep=3)
    pos_tags = pos_tag(tokens)
    tokens = [lemmatizer.lemmatize(w, get_wordnet_pos(t)) for w, t in pos_tags]
    return ' '.join(tokens)

# 5. Hàm trích xuất đặc trưng
if HAS_VADER:
    _va = SentimentIntensityAnalyzer()
    def get_vader(text):
        if not isinstance(text, str) or not text.strip(): return [0.0, 0.0, 1.0, 0.0]
        s = _va.polarity_scores(text)
        return [s['neg'], s['pos'], s['neu'], s['compound']]
else:
    def get_vader(text): return [0.0, 0.0, 1.0, 0.0]

def get_nrc_features(text):
    if not isinstance(text, str) or not text.strip(): return [0.0] * len(NRC_EMOTIONS)
    tokens = text.lower().split()
    n = max(len(tokens), 1)
    counts = {e: 0 for e in NRC_EMOTIONS}
    for tok in tokens:
        for emotion in nrc.get(tok, []):
            if emotion in counts: counts[emotion] += 1
    return [counts[e] / n for e in NRC_EMOTIONS]

def get_structural_features(text):
    if not isinstance(text, str) or not text.strip(): return [0.0] * len(STRUCT_COLS)
    words = text.split()
    n = max(len(words), 1)
    sents = sent_tokenize(text)
    avg_wlen = float(np.mean([len(w) for w in words])) if words else 0.0
    first_person_ratio = sum(1 for t in words if t.lower() in FIRST_PERSON) / n
    return [float(len(text)), float(len(words)), float(len(sents)),
            avg_wlen, float(text.count('!')), float(text.count('?')), first_person_ratio]

def extract_features(raw_text):
    cleaned_text = preprocess(raw_text)
    
    # Ở notebook, lấy từ văn bản gốc (df['text'])
    vader_feat = get_vader(raw_text)
    nrc_feat = get_nrc_features(raw_text)
    struct_feat = get_structural_features(raw_text)
    
    dense = vader_feat + nrc_feat + struct_feat
    
    # DỰ PHÒNG SỬA LỖI 22 FEATURES:
    if scaler is not None:
        expected_len = getattr(scaler, "n_features_in_", len(scaler.mean_))
        if len(dense) < expected_len:
            # Thêm các cột số 0 ảo vào cuối để tránh lỗi mismatch
            dense += [0.0] * (expected_len - len(dense))
            
    return cleaned_text, np.array([dense])

# 6. Gán nhãn Tag và Risk Level
# ─────────────────────────────────────────────
# Topic taxonomy
# ─────────────────────────────────────────────
TOPIC_KEYWORDS = {
    'School/Grade': [
        'fail', 'exam', 'university', 'homework', 'study',
        'grade', 'teacher', 'test', 'class', 'school',
        'college', 'assignment', 'professor', 'academic'
    ],

    'Family/Love': [
        'breakup', 'parents', 'lonely', 'toxic',
        'argument', 'ex', 'boyfriend', 'girlfriend',
        'divorce', 'mom', 'dad', 'family',
        'marriage', 'relationship', 'alone',
        'heartbreak', 'betrayed'
    ],

    'Money/Bet': [
        'loan', 'debt', 'lost', 'gamble',
        'money', 'broke', 'bankrupt', 'bet',
        'poker', 'crypto', 'stock', 'poor',
        'bill', 'rent', 'financial'
    ],

    'Work/Stress': [
        'boss', 'job', 'work', 'fired',
        'unemployed', 'colleague', 'burnout',
        'stress', 'career', 'interview',
        'office', 'salary', 'promotion'
    ],

    'Health/Physical': [
        'pain', 'sick', 'disease', 'hospital',
        'doctor', 'sleep', 'insomnia', 'tired',
        'weight', 'eat', 'hurt', 'illness',
        'surgery', 'cancer'
    ],

    'Mental Health': [
        'depression', 'anxiety', 'panic',
        'therapy', 'trauma', 'ptsd',
        'self harm', 'suicidal',
        'worthless', 'hopeless',
        'empty', 'overthinking'
    ]
}

# ─────────────────────────────────────────────
# Crisis keywords
# ─────────────────────────────────────────────
CRISIS_KEYWORDS = {
    'Severe': [
        'kill myself',
        'want to die',
        'end my life',
        'suicide attempt',
        'take my life',
        'goodbye forever',
        'tonight is the night'
    ],

    'Moderate': [
        'self harm',
        'hurt myself',
        'hopeless',
        'worthless',
        'cannot go on',
        'give up',
        'empty inside',
        'constant pain'
    ]
}
# ─────────────────────────────────────────────
# Multi-label topic tagging
# ─────────────────────────────────────────────
def assign_topic_tags(text):
    text_lower = text.lower()

    topic_scores = {}
    tags = []
    for topic, keywords in TOPIC_KEYWORDS.items():
        score = 0
        for word in keywords:
            # exact word / phrase matching
            pattern = rf'\b{re.escape(word)}\b'
            if re.search(pattern, text_lower):
                score += 1
        topic_scores[topic] = score
        # threshold để tránh noise
        if score > 0:
            tags.append(topic)
    # fallback
    if not tags:
        return "General/Others"
    # sort theo score giảm dần
    tags.sort(key=lambda x: topic_scores[x], reverse=True)
    return ", ".join(tags)

# ─────────────────────────────────────────────
# Risk level classification
# ─────────────────────────────────────────────
def get_level(p_percent):
    # giữ nguyên input/output cũ
    # nhưng thêm hard-rule safety layer
    if isinstance(p_percent, str):
        text = p_percent.lower()
        # severe crisis detection
        for kw in CRISIS_KEYWORDS['Severe']:
            if kw in text:
                return "Severe"
        # moderate crisis detection
        for kw in CRISIS_KEYWORDS['Moderate']:
            if kw in text:
                return "Moderate"
        return "Normal"
    # ML probability fallback
    if p_percent <= 50:
        return "Normal"
    elif 50 < p_percent <= 70:
        return "Mild"
    elif 70 < p_percent <= 90:
        return "Moderate"
    return "Severe"

# 7. Hàm Dự đoán Chính
def predict_depression(text):
    cleaned_text, dense_features = extract_features(text)
    
    level = "Normal"
    prob = 0.0
    tag = assign_topic_tags(text)
    
    if tfidf is not None and scaler is not None and svm_params is not None:
        X_tfidf = tfidf.transform([cleaned_text])
        try:
            X_dense_scaled = scaler.transform(dense_features)
            
            from scipy.sparse import hstack, csr_matrix
            X_all = hstack([X_tfidf, csr_matrix(X_dense_scaled)])
            
            w = svm_params['w']
            b = svm_params['b']
            
            if X_all.shape[1] == len(w):
                z = X_all.dot(w)[0] + b
                z = np.clip(z, -500, 500)
                prob = 1.0 / (1.0 + np.exp(-z))
                level = get_level(prob * 100)
                return level, tag, float(prob)
        except Exception as e:
            print(f"Lỗi khi dự đoán bằng mô hình SVM mới: {e}")
            pass

    if pipeline is not None:
        tfidf_pipe = pipeline.named_steps['tfidf']
        model_pipe = pipeline.named_steps['classifier']
        X_tfidf_pipe = tfidf_pipe.transform([cleaned_text])
        
        if hasattr(model_pipe, "predict_proba"):
            prob = model_pipe.predict_proba(X_tfidf_pipe)[0][1]
        else:
            decision = model_pipe.decision_function(X_tfidf_pipe)[0]
            prob = 1 / (1 + np.exp(-decision))
            
        level = get_level(prob * 100)
        return level, tag, float(prob)

    return "Error (No Model Found)", tag, 0.0


# ──────────────────────────────────────────────────────────
# 8. Hàm giải thích pipeline (dùng cho Demo endpoint)
# ──────────────────────────────────────────────────────────
def pipeline_explain(raw_text: str) -> dict:
    """
    Trả về toàn bộ các bước trung gian của pipeline để hiển thị lên demo.
    """
    import re as _re

    # ── Step 1: Preprocessing trace ──
    trace = []
    text = raw_text

    # HTML entities
    t = _re.sub(r'&amp;|&lt;|&gt;|&quot;|&#39;', ' ', text)
    if t != text:
        trace.append({"step": "HTML entity decode", "icon": "🔤", "before": text, "after": t})
    text = t

    # URLs & mentions
    t = _re.sub(r'http\S+|www\S+', '', text)
    t = _re.sub(r'@\w+|#\w+', '', t)
    t = t.strip()
    if t != text:
        trace.append({"step": "Remove URLs, @mentions, #hashtags", "icon": "🔗", "before": text, "after": t})
    text = t

    # Expand contractions
    t = expand_contractions(text)
    if t != text:
        trace.append({"step": "Expand contractions", "icon": "🔡", "before": text, "after": t})
    text = t

    # Lowercase
    t = text.lower()
    trace.append({"step": "Lowercase", "icon": "Aa", "before": text, "after": t})
    text = t

    # Repeated chars
    t = _re.sub(r'(.)\1{2,}', r'\1\1', text)
    if t != text:
        trace.append({"step": "Limit repeated chars (saaad → saad)", "icon": "✂️", "before": text, "after": t})
    text = t

    # Slang expansion
    words = text.split()
    expanded = []
    slang_changes = []
    for w in words:
        repl = SLANG_DICT.get(w)
        if repl is not None:
            note = f'"{w}" → [removed]' if repl == '' else f'"{w}" → "{repl}"'
            slang_changes.append(note)
            if repl:
                expanded.extend(repl.split())
        else:
            expanded.append(w)
    t = ' '.join(expanded)
    if slang_changes:
        trace.append({"step": "Slang/Contraction dictionary lookup", "icon": "📖",
                      "note": ', '.join(slang_changes), "before": text, "after": t})
    text = t

    # Remove non-alpha
    t = _re.sub(r'[^a-z\s]', ' ', text)
    t = _re.sub(r'\s+', ' ', t).strip()
    if t != text:
        trace.append({"step": "Remove punctuation & special chars", "icon": "🧼", "before": text, "after": t})
    text = t

    # Tokenize & filter stopwords
    all_tokens = word_tokenize(text)
    kept_tokens = []
    removed_tokens = []
    for w in all_tokens:
        if w in stop_words or len(w) <= 1 or len(w) >= 20:
            removed_tokens.append(w)
        else:
            kept_tokens.append(w)
    trace.append({"step": "Remove stopwords (keeping negation words)", "icon": "🚫",
                  "kept": kept_tokens, "removed": removed_tokens})

    # Limit repeat
    kept_tokens = limit_repeat(kept_tokens, max_rep=3)

    # POS-aware lemmatization
    pos_tags = pos_tag(kept_tokens)
    lemma_pairs = [
        {"orig": w, "lemma": lemmatizer.lemmatize(w, get_wordnet_pos(t))}
        for w, t in pos_tags
    ]
    trace.append({"step": "POS-aware Lemmatization", "icon": "🌱", "lemma_pairs": lemma_pairs})

    final_tokens = [p["lemma"] for p in lemma_pairs]
    final_text = ' '.join(final_tokens)

    # ── Step 2: Feature extraction ──
    vader_scores = get_vader(raw_text)
    nrc_raw = get_nrc_features(raw_text)

    # NRC hit tracing
    nrc_hits = {}
    for tok in raw_text.lower().split():
        emotions = nrc.get(tok, set())
        if emotions:
            nrc_hits[tok] = list(emotions)

    nrc_scores = {e: round(v, 4) for e, v in zip(NRC_EMOTIONS, nrc_raw)}
    struct_raw = get_structural_features(raw_text)
    struct_scores = {k: v for k, v in zip(STRUCT_COLS, struct_raw)}

    vader_dict = {
        "vader_neg": round(vader_scores[0], 4),
        "vader_pos": round(vader_scores[1], 4),
        "vader_neu": round(vader_scores[2], 4),
        "vader_compound": round(vader_scores[3], 4),
    }

    # ── Step 3: Classification ──
    level, tag, prob = predict_depression(raw_text)

    # ── Step 4: Tag matching detail ──
    topic_keywords = {
        'School/Grade':   ['fail', 'exam', 'university', 'homework', 'study', 'grade', 'teacher', 'test', 'class', 'school', 'college', 'assignment'],
        'Family/Love':    ['breakup', 'parents', 'lonely', 'toxic', 'argument', 'ex', 'boyfriend', 'girlfriend', 'divorce', 'mom', 'dad', 'family', 'marriage', 'relationship', 'alone'],
        'Money/Bet':      ['loan', 'debt', 'lost', 'gamble', 'money', 'broke', 'bankrupt', 'bet', 'poker', 'crypto', 'stock', 'poor', 'bill'],
        'Work/Stress':    ['boss', 'job', 'work', 'fired', 'unemployed', 'colleague', 'burnout', 'stress', 'career', 'interview'],
        'Health/Physical':['pain', 'sick', 'disease', 'hospital', 'doctor', 'sleep', 'insomnia', 'tired', 'weight', 'eat', 'hurt'],
    }
    lower = raw_text.lower()
    tag_detail = {}
    for topic, keywords in topic_keywords.items():
        hits = [k for k in keywords if _re.search(rf'\b{k}\b', lower)]
        tag_detail[topic] = {"keywords": keywords, "hits": hits, "matched": len(hits) > 0}

    return {
        "raw_text": raw_text,
        "preprocessing": {
            "trace": trace,
            "final_text": final_text,
            "final_tokens": final_tokens,
        },
        "features": {
            "vader": vader_dict,
            "nrc": {"scores": nrc_scores, "hits": nrc_hits},
            "structural": struct_scores,
            "tfidf_vocab_size": getattr(tfidf, 'vocabulary_', {}) and len(tfidf.vocabulary_),
        },
        "classification": {
            "probability": round(float(prob), 4),
            "level": level,
            "thresholds": {"Normal": "≤50%", "Mild": "≤70%", "Moderate": "≤90%", "Severe": ">90%"},
        },
        "tagging": {
            "final_tag": tag,
            "detail": tag_detail,
        },
    }
