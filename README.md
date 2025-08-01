# Grammar and Paraphrasing Tool

An open-source grammar correction and paraphrasing tool with capabilities similar to Grammarly, using state-of-the-art NLP models.

## 📖 Overview

This project implements a complete language improvement system with two core capabilities:
1. **Grammar correction** - Fix grammatical errors, punctuation, and spelling
2. **Text paraphrasing** - Rewrite text while preserving its original meaning

The system provides multiple interfaces (CLI, Web UI, API) and is designed for both performance and accuracy. It leverages transformer-based models fine-tuned specifically for grammar correction and paraphrasing tasks.

## 🧠 Models & Theory

### Grammar Correction

**Model**: [Grammar Error Correcter v1](https://huggingface.co/prithivida/grammar_error_correcter_v1)

**Why this model?**
- Fine-tuned T5 model specifically for grammar correction
- Trained on high-quality grammar correction datasets
- Optimized for practical applications with good accuracy/performance balance
- Smaller and faster than many alternatives while maintaining high accuracy

**How it works**:
This T5-based model works as a sequence-to-sequence transformer that:
1. Tokenizes the input text
2. Passes the tokens through a transformer encoder-decoder architecture
3. Learns to transform sentences with grammatical errors into corrected versions
4. Applies token-level operations (insert, delete, replace) based on the learned patterns

### Paraphrasing

We use two different models optimized for different text lengths:

**Short-form paraphrasing**:
- **Model**: `humarin/chatgpt_paraphraser_on_T5_base`
- **Architecture**: T5 (Text-to-Text Transfer Transformer)
- **Why**: Fine-tuned specifically for paraphrasing using ChatGPT-generated pairs
- **Strengths**: Good for sentences and short paragraphs (1-3 sentences)

**Long-form paraphrasing**:
- **Model**: `facebook/bart-large-cnn`
- **Architecture**: BART (Bidirectional and Auto-Regressive Transformers)
- **Why**: Pre-trained for text summarization and excellent at preserving context while rephrasing
- **Strengths**: Better context preservation for longer texts (multiple paragraphs)

**How paraphrasing works**:
1. Input text is tokenized
2. Special tokens/prompts are added (e.g., "paraphrase: " prefix for T5)
3. Beam search with sampling generates multiple paraphrase candidates
4. Parameters like temperature and top-p control creativity vs. accuracy
5. Post-processing ensures outputs differ from input text

## 🔧 Technical Implementation

### Architecture

```
┌─────────────┐       ┌────────────┐       ┌─────────────┐
│             │       │            │       │             │
│  Streamlit  │◄─────►│  FastAPI   │◄─────►│  HuggingFace│
│    UI       │       │  Backend   │       │   Models    │
│             │       │            │       │             │
└─────────────┘       └────────────┘       └─────────────┘
       ▲                                          ▲
       │                                          │
       │                                          │
       ▼                                          ▼
┌─────────────┐                           ┌─────────────┐
│             │                           │             │
│  CLI Tool   │                           │  Benchmark  │
│             │                           │  Scripts    │
└─────────────┘                           └─────────────┘
```

### Tech Stack

- **Frontend**: Streamlit for responsive web UI
- **Backend**: FastAPI for efficient API endpoints
- **ML Framework**: HuggingFace Transformers
- **CLI**: Typer + Rich for beautiful command-line interface
- **Processing**: PyTorch for tensor operations

## 📊 Benchmarking

The project includes benchmarking tools to evaluate model performance:

### Grammar Correction Benchmarks

| Metric | GECToR Performance |
|--------|-------------------|
| Precision | ~70% |
| Recall | ~40% |
| F0.5 | ~60% |
| Latency | ~200ms per sentence |

Common datasets for GEC evaluation:
- CoNLL-2014 Shared Task
- BEA-2019 Shared Task
- JFLEG fluency dataset

### Paraphrasing Benchmarks

| Metric | T5 (Short) | BART (Long) |
|--------|------------|-------------|
| BLEU | ~0.65 | ~0.60 |
| ROUGE | ~0.75 | ~0.70 |
| Semantic Similarity | ~0.85 | ~0.80 |
| Latency | ~300ms | ~500ms |

Common datasets for paraphrase evaluation:
- MRPC (Microsoft Research Paraphrase Corpus)
- Quora Question Pairs
- ParaNMT-50M

## 🚀 Installation

### Using Conda (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/grammarly-benchmarking.git
cd grammarly-benchmarking

# Install Miniconda if you don't have it
# For macOS:
# wget https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-arm64.sh -O ~/miniconda.sh
# bash ~/miniconda.sh -b -p $HOME/miniconda
# export PATH="$HOME/miniconda/bin:$PATH"

# Create and activate the conda environment
conda env create -f environment.yml
conda activate grammar-tool
```

### Using Pip (Alternative)

```bash
# Clone the repository
git clone https://github.com/yourusername/grammarly-benchmarking.git
cd grammarly-benchmarking

# Create and activate a Python 3.12 virtual environment
python3.12 -m venv venv
source venv/bin/activate

# Upgrade build tools
pip install --upgrade pip setuptools wheel

# Install dependencies
pip install -r requirements.txt
```

## 📝 Usage

### CLI

```bash
# Grammar correction
python cli.py correct "This are an error in sentence."

# Paraphrasing
python cli.py paraphrase "This is a sentence to paraphrase." --type short
```

### Web Interface

```bash
# Start both API and UI in one command
python run.py

# Or start them separately
python run.py --api-only  # In one terminal
python run.py --ui-only   # In another terminal
```

## 🔍 How to Improve Model Performance

### Grammar Correction Enhancements

1. **Fine-tuning on domain-specific data**:
   - Fine-tune GECToR on text from your specific domain (legal, medical, academic)
   - Create synthetic training data by introducing realistic errors to correct text

2. **Model ensemble approach**:
   - Combine multiple GEC models (GECToR + T5 + GPT)
   - Use voting mechanisms for higher confidence corrections

3. **Rule-based post-processing**:
   - Add custom rules for common error patterns not caught by the model
   - Implement language-specific grammar checkers for multilingual support

### Paraphrasing Enhancements

1. **Better prompt engineering**:
   - Craft specific prompts for different paraphrasing styles (simplify, formalize, etc.)
   - Use few-shot examples for improved contextual understanding

2. **Custom fine-tuning**:
   - Fine-tune on high-quality paraphrase pairs for your specific domain
   - Optimize for specific metrics (fluency, meaning preservation, lexical diversity)

3. **Paraphrase filtering**:
   - Implement semantic similarity checks to ensure meaning preservation
   - Use perplexity measures to filter out low-quality paraphrases

## 🔮 Future Scope

### Short-term Improvements

1. **Multilingual support**:
   - Add models for languages beyond English
   - Implement language detection for automatic model selection

2. **Enhanced UI features**:
   - Real-time grammar checking as you type
   - Inline suggestions and highlighting
   - Multiple paraphrasing styles (formal, casual, simple)

3. **Performance optimization**:
   - Model quantization for faster inference
   - Batch processing for multiple sentences
   - Caching frequently used corrections

### Long-term Vision

1. **Custom model training**:
   - Train custom models from scratch on specialized datasets
   - Develop lighter, faster models for edge deployment

2. **Advanced features**:
   - Style transfer (change writing style while preserving content)
   - Tone adjustment (friendly, professional, academic)
   - Text simplification for different reading levels

3. **Integration capabilities**:
   - Browser extensions
   - Document editor plugins
   - API integration with other NLP services

## 📜 License

This project is licensed under the Apache License 2.0 - see the LICENSE file for details.

## 🙏 Acknowledgements

- HuggingFace for providing pre-trained models and the Transformers library
- Grammarly for the GECToR model research
- The open source NLP community for benchmarks and datasets 