# NLP Pipeline & Machine Learning Explanation

## 1. Why Indicator-Preserving Preprocessing?

Naive text cleaners often run `re.sub(r'[^a-zA-Z]', ' ', text)`, which **destroys valuable spam signals**:
- URLs (`https://...`) disappear into random fragments or empty space.
- Currency symbols (`$`, `£`, `€`) are deleted completely.
- Numbers (`100`, `50%`, `24`) vanish.
- Excessive exclamation marks (`!!!`) are lost.

Our `EmailTextPreprocessor` in `backend/nlp/preprocessing.py` **converts those signals into canonical tokens before punctuation removal**:
- URLs → `urltoken`
- Email addresses → `emailtoken`
- Currency symbols → `currencytoken`
- Percentages → `percenttoken`
- Numbers → `numbertoken`
- Exclamation bursts → `exclamationtoken`

This lets TF-IDF and Multinomial Naive Bayes learn the statistical weight of *having links, currency, or urgency* without memorizing specific dollar amounts or one-off domains.

## 2. Tokenization, Curated Stopwords & Stemming

1. **Lowercasing & Whitespace Normalization:** Standardizes `"FREE"` and `"Free"` into `"free"`.
2. **NLTK Tokenization (`word_tokenize`):** Splits sentences cleanly into tokens.
3. **Curated Stopword Removal:** Removes common English filler words (`the`, `is`, `an`, `of`) while **retaining negation and urgency markers** (`not`, `no`, `never`, `now`, `only`, `you`, `your`), because phrases like `"not spam"` or `"act now"` carry strong signal.
4. **Porter Stemming:** Maps `"claiming"`, `"claimed"`, and `"claims"` to `"claim"` so vocabulary stays compact and generalizes better across unseen emails.

## 3. Feature Extraction: Bag of Words vs TF-IDF

- **CountVectorizer (Bag of Words):** Counts raw word occurrences. High-frequency generic words can dominate long emails.
- **TfidfVectorizer (Term Frequency–Inverse Document Frequency):** Rewards words that appear noticeably in a specific email while down-weighting words that appear in almost every email across the inbox. Using `ngram_range=(1, 2)` captures both single words (`urgent`) and two-word phrases (`click here`, `free cash`, `pull request`).

## 4. How Multinomial Naive Bayes Works

Given an email represented by feature vector $\mathbf{x} = (x_1, x_2, \dots, x_V)$:

$$P(y \mid \mathbf{x}) \propto P(y) \prod_{i=1}^{V} P(w_i \mid y)^{x_i}$$

In log-space (which prevents numerical underflow):

$$\log P(y \mid \mathbf{x}) = \log P(y) + \sum_{i=1}^{V} x_i \cdot \log P(w_i \mid y) + \text{const}$$

For any word/bigram $w_i$ present in the email, its exact **log-odds contribution** toward Spam vs Ham is:

$$\Delta_i = x_i \cdot \left(\log P(w_i \mid \text{Spam}) - \log P(w_i \mid \text{Ham})\right)$$

- If $\Delta_i > 0$, token $w_i$ pushes the prediction toward **Spam**.
- If $\Delta_i < 0$, token $w_i$ pushes the prediction toward **Ham**.

This is what powers the **Model Token Log-Odds Indicators** panel in the UI!
