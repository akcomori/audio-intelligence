#!/usr/bin/env node

/**
 * Behavioral Analyzer
 * Extracts DISC, MBTI, Enneagram patterns from transcripts
 * Analyzes speech patterns, keywords, emotional tone
 */

const fs = require('fs');
const path = require('path');
const yaml = require('js-yaml');
const { Analyzer } = require('natural');
const sentiment = require('sentiment');

// Load knowledge bases
const DISC_DATA = yaml.load(fs.readFileSync(path.join(__dirname, '../data/disc-indicators.yaml'), 'utf8'));
const MBTI_DATA = yaml.load(fs.readFileSync(path.join(__dirname, '../data/mbti-patterns.yaml'), 'utf8'));
const ENNEAGRAM_DATA = yaml.load(fs.readFileSync(path.join(__dirname, '../data/enneagram-traits.yaml'), 'utf8'));
const COGNITIVE_DATA = yaml.load(fs.readFileSync(path.join(__dirname, '../data/cognitive-patterns.yaml'), 'utf8'));
const COMM_DATA = yaml.load(fs.readFileSync(path.join(__dirname, '../data/communication-styles.yaml'), 'utf8'));

class BehavioralAnalyzer {
    constructor() {
        this.sentimentAnalyzer = new sentiment.Analyzer();
    }

    /**
     * Analyze transcript for behavioral patterns
     */
    analyze(transcript, speakerId = null) {
        console.log(`Analyzing transcript...`);

        const results = {
            speakerId: speakerId,
            analyzedAt: new Date().toISOString(),
            disc: this.analyzeDISC(transcript),
            mbti: this.analyzeMBTI(transcript),
            enneagram: this.analyzeEnneagram(transcript),
            emotionalMetrics: this.analyzeEmotions(transcript),
            cognitiveStyle: this.analyzeCognitive(transcript),
            communicationStyle: this.analyzeCommunication(transcript),
            speechMetrics: this.analyzeSpeech(transcript)
        };

        return results;
    }

    /**
     * Analyze DISC patterns
     */
    analyzeDISC(text) {
        const lowercase = text.toLowerCase();
        const words = lowercase.split(/\s+/);

        const scores = {
            dominance: 0,
            influence: 0,
            steadiness: 0,
            conscientiousness: 0
        };

        const indicators = {
            dominance: [],
            influence: [],
            steadiness: [],
            conscientiousness: []
        };

        // Check keywords for each DISC style
        for (const [style, data] of Object.entries(DISC_DATA)) {
            if (!scores.hasOwnProperty(style)) continue;

            // Keywords (weight: 1)
            if (data.keywords) {
                for (const keyword of data.keywords) {
                    const count = this.countOccurrences(text, keyword);
                    scores[style] += count;
                    if (count > 0) {
                        indicators[style].push({ type: 'keyword', value: keyword, count });
                    }
                }
            }

            // Phrases (weight: 2)
            if (data.phrases) {
                for (const phrase of data.phrases) {
                    const count = this.countOccurrences(text, phrase);
                    scores[style] += count * 2;
                    if (count > 0) {
                        indicators[style].push({ type: 'phrase', value: phrase, count });
                    }
                }
            }
        }

        // Normalize to 0-100
        const total = Object.values(scores).reduce((a, b) => a + b, 1);
        for (const key in scores) {
            scores[key] = Math.round((scores[key] / total) * 100);
        }

        // Determine primary style
        const primaryStyle = Object.keys(scores).reduce((a, b) =>
            scores[a] > scores[b] ? a : b
        );

        return {
            scores,
            primaryStyle: primaryStyle[0].toUpperCase(),
            confidence: Math.min((Object.values(scores).reduce((a, b) => Math.max(a, b)) / 100), 1),
            indicators
        };
    }

    /**
     * Analyze MBTI patterns
     */
    analyzeMBTI(text) {
        const lowercase = text.toLowerCase();

        const dimensions = {
            EI: 0,   // Extroversion vs Introversion
            NS: 0,   // Intuition vs Sensing
            TF: 0,   // Thinking vs Feeling
            JP: 0    // Judging vs Perceiving
        };

        // E vs I
        const eIndicators = MBTI_DATA.extraversion_vs_introversion.extraversion.indicators;
        const iIndicators = MBTI_DATA.extraversion_vs_introversion.introversion.indicators;
        dimensions.EI = this.scoreIndicators(text, eIndicators) - this.scoreIndicators(text, iIndicators);

        // N vs S
        const nIndicators = MBTI_DATA.intuition_vs_sensing.intuition.indicators;
        const sIndicators = MBTI_DATA.intuition_vs_sensing.sensing.indicators;
        dimensions.NS = this.scoreIndicators(text, nIndicators) - this.scoreIndicators(text, sIndicators);

        // T vs F
        const tIndicators = MBTI_DATA.thinking_vs_feeling.thinking.indicators;
        const fIndicators = MBTI_DATA.thinking_vs_feeling.feeling.indicators;
        dimensions.TF = this.scoreIndicators(text, tIndicators) - this.scoreIndicators(text, fIndicators);

        // J vs P
        const jIndicators = MBTI_DATA.judging_vs_perceiving.judging.indicators;
        const pIndicators = MBTI_DATA.judging_vs_perceiving.perceiving.indicators;
        dimensions.JP = this.scoreIndicators(text, jIndicators) - this.scoreIndicators(text, pIndicators);

        // Clamp to -100 to +100
        for (const key in dimensions) {
            dimensions[key] = Math.max(-100, Math.min(100, dimensions[key]));
        }

        // Determine type
        const type =
            (dimensions.EI > 0 ? 'E' : 'I') +
            (dimensions.NS > 0 ? 'N' : 'S') +
            (dimensions.TF > 0 ? 'T' : 'F') +
            (dimensions.JP > 0 ? 'J' : 'P');

        return {
            type,
            dimensions,
            confidence: Math.min(
                (Math.abs(dimensions.EI) + Math.abs(dimensions.NS) + Math.abs(dimensions.TF) + Math.abs(dimensions.JP)) / 400,
                1
            )
        };
    }

    /**
     * Analyze Enneagram patterns
     */
    analyzeEnneagram(text) {
        const lowercase = text.toLowerCase();
        const scores = {};

        for (const [typeKey, typeData] of Object.entries(ENNEAGRAM_DATA.types)) {
            const typeNum = parseInt(typeKey.replace('type_', ''));
            scores[typeNum] = 0;

            // Check keywords
            if (typeData.keywords) {
                scores[typeNum] += this.scoreIndicators(text, typeData.keywords);
            }

            // Check behaviors
            if (typeData.behaviors) {
                scores[typeNum] += this.scoreIndicators(text, typeData.behaviors);
            }
        }

        // Find primary type
        const primaryType = Object.keys(scores).reduce((a, b) =>
            scores[a] > scores[b] ? a : b
        );

        return {
            primaryType: parseInt(primaryType),
            scores,
            confidence: Math.min((scores[primaryType] / 100), 1)
        };
    }

    /**
     * Analyze emotional metrics
     */
    analyzeEmotions(text) {
        const sentences = text.match(/[^.!?]+[.!?]+/g) || [text];
        let totalSentiment = 0;
        const emotions = {};

        for (const sentence of sentences) {
            const result = this.sentimentAnalyzer.analyze(sentence);
            totalSentiment += result.score;
        }

        // Normalize sentiment
        const avgSentiment = sentences.length > 0 ? totalSentiment / sentences.length : 0;
        const normalizedSentiment = Math.max(-1, Math.min(1, avgSentiment / 5));

        // Detect emotions (simplified)
        const emotionKeywords = {
            joy: ['feliz', 'alegre', 'adorei', 'amei', 'perfeito', 'incrível'],
            sadness: ['triste', 'mal', 'pior', 'péssimo', 'deprimido'],
            anger: ['raiva', 'furioso', 'irritado', 'pissed', 'furious'],
            fear: ['medo', 'assustado', 'nervoso', 'ansiedad', 'worried'],
            neutral: ['ok', 'tudo bem', 'normal', 'regular']
        };

        for (const [emotion, keywords] of Object.entries(emotionKeywords)) {
            emotions[emotion] = this.scoreIndicators(text, keywords);
        }

        return {
            overallSentiment: Math.round(normalizedSentiment * 100) / 100,
            dominantEmotions: Object.keys(emotions).sort((a, b) => emotions[b] - emotions[a]).slice(0, 3),
            emotionScores: emotions,
            emotionalIntensity: Math.min(Math.abs(normalizedSentiment), 1)
        };
    }

    /**
     * Analyze cognitive style
     */
    analyzeCognitive(text) {
        const cognitive = COGNITIVE_DATA.cognitive_dimensions;

        return {
            abstractVsConcrete: this.scoreIndicators(text, cognitive.abstract_vs_concrete.abstract_indicators.keywords) -
                this.scoreIndicators(text, cognitive.abstract_vs_concrete.concrete_indicators.keywords),
            analyticalVsIntuitive: this.scoreIndicators(text, cognitive.analytical_vs_intuitive.analytical_indicators.keywords) -
                this.scoreIndicators(text, cognitive.analytical_vs_intuitive.intuitive_indicators.keywords),
            verbalVsVisual: this.scoreIndicators(text, cognitive.verbal_vs_visual.verbal_indicators.keywords) -
                this.scoreIndicators(text, cognitive.verbal_vs_visual.visual_indicators.keywords),
            linearVsNonlinear: this.scoreIndicators(text, cognitive.linear_vs_nonlinear.linear_indicators.keywords) -
                this.scoreIndicators(text, cognitive.linear_vs_nonlinear.nonlinear_indicators.keywords)
        };
    }

    /**
     * Analyze communication style
     */
    analyzeCommunication(text) {
        const comm = COMM_DATA.communication_dimensions;

        return {
            directness: Math.max(0, Math.min(100, 50 + (this.scoreIndicators(text, comm.directness.very_direct.keywords) -
                this.scoreIndicators(text, comm.directness.diplomatic.keywords)))),
            formality: Math.max(0, Math.min(100, 50 + (this.scoreIndicators(text, comm.formality.very_formal.keywords) -
                this.scoreIndicators(text, comm.formality.very_casual.keywords)))),
            detailOrientation: Math.max(0, Math.min(100, 50 + (this.scoreIndicators(text, comm.detail_orientation.detail_focused.keywords) -
                this.scoreIndicators(text, comm.detail_orientation.big_picture.keywords)))),
            emotionalExpression: Math.max(0, Math.min(100, 50 + (this.scoreIndicators(text, comm.emotional_expression.very_expressive.keywords) -
                this.scoreIndicators(text, comm.emotional_expression.reserved.keywords))))
        };
    }

    /**
     * Analyze speech metrics
     */
    analyzeSpeech(text) {
        const words = text.split(/\s+/);
        const sentences = text.match(/[^.!?]+[.!?]+/g) || [];

        // Estimate WPM (assuming 150 WPM average speech rate)
        const estimatedMinutes = text.length / (150 * 5); // ~5 chars per word
        const wordsPerMinute = estimatedMinutes > 0 ? Math.round(words.length / estimatedMinutes) : 0;

        return {
            wordsPerMinute: Math.min(wordsPerMinute, 300),
            wordCount: words.length,
            sentenceCount: sentences.length,
            avgWordLength: words.length > 0 ? Math.round(text.length / words.length) : 0,
            interruptionCount: this.countOccurrences(text, '...') + this.countOccurrences(text, '—')
        };
    }

    /**
     * Helper: count occurrences of a string in text
     */
    countOccurrences(text, str) {
        const regex = new RegExp(`\\b${str}\\b`, 'gi');
        const matches = text.match(regex);
        return matches ? matches.length : 0;
    }

    /**
     * Helper: score indicators
     */
    scoreIndicators(text, indicators) {
        if (!Array.isArray(indicators)) return 0;
        let score = 0;
        for (const indicator of indicators) {
            score += this.countOccurrences(text, indicator);
        }
        return score;
    }
}

// CLI
async function main() {
    if (process.argv.length < 3) {
        console.log('Usage: node behavioral-analyzer.js <transcript_file>');
        console.log('Example: node behavioral-analyzer.js transcript.json');
        process.exit(1);
    }

    const transcriptFile = process.argv[2];

    if (!fs.existsSync(transcriptFile)) {
        console.error(`Error: File not found: ${transcriptFile}`);
        process.exit(1);
    }

    // Load transcript
    const data = JSON.parse(fs.readFileSync(transcriptFile, 'utf8'));
    const transcript = data.transcript?.text || data.text || '';

    if (!transcript) {
        console.error('Error: No transcript text found');
        process.exit(1);
    }

    // Analyze
    const analyzer = new BehavioralAnalyzer();
    const results = analyzer.analyze(transcript);

    // Output
    console.log('\n✅ Behavioral Analysis Complete\n');
    console.log('DISC:', results.disc.primaryStyle, `(${results.disc.scores})`);
    console.log('MBTI:', results.mbti.type);
    console.log('Enneagram:', `Type ${results.enneagram.primaryType}`);
    console.log('Sentiment:', results.emotionalMetrics.overallSentiment);

    // Save results
    const outputFile = transcriptFile.replace(/\.json$/, '-analyzed.json');
    fs.writeFileSync(outputFile, JSON.stringify(results, null, 2));
    console.log(`\nSaved: ${outputFile}`);
}

if (require.main === module) {
    main().catch(err => {
        console.error('Error:', err);
        process.exit(1);
    });
}

module.exports = { BehavioralAnalyzer };
