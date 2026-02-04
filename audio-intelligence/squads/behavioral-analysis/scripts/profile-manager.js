#!/usr/bin/env node

/**
 * Profile Manager
 * Creates, updates, and manages person behavioral profiles
 * Tracks history and longitudinal patterns
 */

const fs = require('fs');
const path = require('path');
const yaml = require('js-yaml');

class ProfileManager {
    constructor(profilesDir) {
        this.profilesDir = profilesDir;
        this.ensureDirectory(profilesDir);
    }

    ensureDirectory(dir) {
        if (!fs.existsSync(dir)) {
            fs.mkdirSync(dir, { recursive: true });
        }
    }

    /**
     * Create or get person profile directory
     */
    getProfileDir(personId) {
        const dir = path.join(this.profilesDir, personId);
        this.ensureDirectory(dir);
        this.ensureDirectory(path.join(dir, 'history'));
        return dir;
    }

    /**
     * Slugify person name to ID
     */
    nameToSlug(name) {
        return name
            .toLowerCase()
            .trim()
            .replace(/\s+/g, '-')
            .replace(/[^a-z0-9-]/g, '')
            .replace(/-+/g, '-')
            .replace(/^-+|-+$/g, '');
    }

    /**
     * Create new person profile
     */
    createProfile(name, role = 'colleague', initialData = {}) {
        const personId = this.nameToSlug(name);
        const profileDir = this.getProfileDir(personId);

        const profile = {
            id: personId,
            name,
            role,
            firstSeen: new Date().toISOString(),
            lastUpdated: new Date().toISOString(),
            sessionCount: 0,
            totalDuration: 0,
            disc: {
                dominance: 0,
                influence: 0,
                steadiness: 0,
                conscientiousness: 0,
                primaryStyle: null,
                confidence: 0
            },
            mbti: {
                type: null,
                confidence: 0,
                dimensions: { EI: 0, NS: 0, TF: 0, JP: 0 }
            },
            enneagram: {
                primaryType: null,
                confidence: 0
            },
            emotionalPatterns: {
                dominantEmotions: [],
                averageSentiment: 0,
                emotionalVariability: 0
            },
            cognitiveStyle: {
                abstractVsConcrete: 0,
                analyticalVsIntuitive: 0,
                verbalVsVisual: 0,
                linearVsNonlinear: 0
            },
            communicationStyle: {
                directness: 50,
                formality: 50,
                detailOrientation: 50,
                emotionalExpression: 50,
                preferredTopics: [],
                preferredChannels: []
            },
            relationshipInsights: {
                howToCommunicate: '',
                howToConnect: '',
                howToDeepen: '',
                motivations: [],
                stressors: [],
                strengths: [],
                developmentAreas: []
            },
            history: [],
            metadata: {
                dataQuality: 0,
                manualEdits: 0,
                tags: []
            },
            ...initialData
        };

        // Save YAML
        this.saveProfileYAML(personId, profile);

        // Save Markdown
        this.saveProfileMarkdown(personId, profile);

        console.log(`✅ Created profile: ${name} (${personId})`);
        return profile;
    }

    /**
     * Load profile
     */
    loadProfile(personId) {
        const yamlFile = path.join(this.getProfileDir(personId), 'profile.yaml');

        if (!fs.existsSync(yamlFile)) {
            return null;
        }

        try {
            const content = fs.readFileSync(yamlFile, 'utf8');
            return yaml.load(content);
        } catch (err) {
            console.error(`Error loading profile ${personId}:`, err);
            return null;
        }
    }

    /**
     * Update profile with new analysis
     */
    updateProfile(personId, analysisData) {
        let profile = this.loadProfile(personId);

        if (!profile) {
            console.warn(`Profile not found: ${personId}, creating new one`);
            profile = this.createProfile(personId);
        }

        // Merge new analysis (weighted average for convergence)
        const weight = 1 / (profile.sessionCount + 1); // New data gets less weight initially

        // Update DISC
        if (analysisData.disc) {
            const disc = analysisData.disc;
            for (const key in disc.scores) {
                profile.disc[key] = Math.round(profile.disc[key] * (1 - weight) + disc.scores[key] * weight);
            }
            profile.disc.primaryStyle = disc.primaryStyle;
            profile.disc.confidence = Math.max(profile.disc.confidence, disc.confidence);
        }

        // Update MBTI
        if (analysisData.mbti) {
            const mbti = analysisData.mbti;
            if (!profile.mbti.type) {
                profile.mbti = mbti;
            }
            profile.mbti.confidence = Math.max(profile.mbti.confidence, mbti.confidence);
        }

        // Update Enneagram
        if (analysisData.enneagram) {
            const enn = analysisData.enneagram;
            if (!profile.enneagram.primaryType) {
                profile.enneagram = enn;
            }
        }

        // Update emotions
        if (analysisData.emotionalMetrics) {
            const emotions = analysisData.emotionalMetrics;
            profile.emotionalPatterns.averageSentiment =
                (profile.emotionalPatterns.averageSentiment * (1 - weight) + emotions.overallSentiment * weight);
            profile.emotionalPatterns.dominantEmotions = emotions.dominantEmotions;
        }

        // Update metadata
        profile.sessionCount += 1;
        profile.lastUpdated = new Date().toISOString();
        profile.metadata.dataQuality = Math.min(profile.sessionCount / 5, 1); // 5 sessions = 100% quality

        // Add to history
        const historyEntry = {
            date: new Date().toISOString(),
            sessionId: analysisData.sessionId || `session-${Date.now()}`,
            topics: analysisData.topics || [],
            sentiment: analysisData.emotionalMetrics?.overallSentiment || 0,
            notes: analysisData.notes || ''
        };
        profile.history.push(historyEntry);

        // Generate insights
        profile.relationshipInsights = this.generateInsights(profile);

        // Save
        this.saveProfileYAML(personId, profile);
        this.saveProfileMarkdown(personId, profile);
        this.saveHistoryEntry(personId, historyEntry);

        console.log(`✅ Updated profile: ${personId} (Session ${profile.sessionCount})`);
        return profile;
    }

    /**
     * Generate relationship insights
     */
    generateInsights(profile) {
        const disc = profile.disc;
        const mbti = profile.mbti;

        let howToCommunicate = '';
        let howToConnect = '';
        let howToDeepen = '';
        const motivations = [];
        const stressors = [];

        // DISC-based insights
        if (disc.primaryStyle === 'D') {
            howToCommunicate = 'Seja direto e focado em resultados. Apresente dados objetivos e seja conciso. Evite detalhes desnecessários.';
            howToConnect = 'Discuta desafios estratégicos e objetivos ambiciosos. Reconheça competência e resultados. Respeite sua autonomia.';
            howToDeepen = 'Mostre vulnerabilidade estratégica. Peça conselhos em problemas complexos. Reconheça liderança.';
            motivations.push('Alcance de metas', 'Controle e autonomia', 'Eficiência e resultados');
            stressors.push('Ineficiência', 'Microgerenciamento', 'Falta de progresso');
        } else if (disc.primaryStyle === 'I') {
            howToCommunicate = 'Use entusiasmo e engage com histórias. Seja dinâmico e social. Crie um ambiente divertido.';
            howToConnect = 'Participe de eventos sociais e celebrações. Seja reconhecedor publicamente. Inclua em decisões.';
            howToDeepen = 'Compartilhe histórias pessoais. Crie experiências memoráveis. Demonstre lealdade duradoura.';
            motivations.push('Interação com pessoas', 'Reconhecimento público', 'Oportunidades sociais');
            stressors.push('Isolamento', 'Crítica pública', 'Rejeição social');
        } else if (disc.primaryStyle === 'S') {
            howToCommunicate = 'Seja paciente e suportivo. Ofereça consistência e estabilidade. Evite mudanças abruptas.';
            howToConnect = 'Ofereça apoio genuíno. Mostre continuidade nas relações. Seja confiável.';
            howToDeepen = 'Demonstre comprometimento longo prazo. Ofereça segurança. Seja paciente com processo.';
            motivations.push('Estabilidade e segurança', 'Harmonia nos relacionamentos', 'Apoio genuíno');
            stressors.push('Conflito', 'Mudança rápida', 'Falta de suporte');
        } else if (disc.primaryStyle === 'C') {
            howToCommunicate = 'Apresente dados e análise detalhada. Seja preciso e sistemático. Forneça documentação.';
            howToConnect = 'Respeite competência técnica. Reconheça qualidade do trabalho. Seja profissional.';
            howToDeepen = 'Ofereça oportunidades de aprimoramento. Crie espaço para reflexão. Seja consistentemente confiável.';
            motivations.push('Qualidade e precisão', 'Conformidade com padrões', 'Expertise reconhecida');
            stressors.push('Erros e ineficiência', 'Falta de clareza', 'Padrões violados');
        }

        return {
            howToCommunicate,
            howToConnect,
            howToDeepen,
            motivations: [...new Set([...motivations, ...profile.relationshipInsights.motivations])],
            stressors: [...new Set([...stressors, ...profile.relationshipInsights.stressors])],
            strengths: this.identifyStrengths(profile),
            developmentAreas: this.identifyDevelopmentAreas(profile)
        };
    }

    identifyStrengths(profile) {
        const strengths = [];
        if (profile.disc.dominance > 70) strengths.push('Liderança decisiva');
        if (profile.disc.influence > 70) strengths.push('Carisma interpessoal');
        if (profile.disc.steadiness > 70) strengths.push('Confiabilidade consistente');
        if (profile.disc.conscientiousness > 70) strengths.push('Atenção à qualidade');
        return strengths;
    }

    identifyDevelopmentAreas(profile) {
        const areas = [];
        if (profile.disc.dominance > 80) areas.push('Flexibilidade nas decisões');
        if (profile.disc.steadiness > 80) areas.push('Iniciativa proativa');
        if (profile.disc.conscientiousness > 80) areas.push('Tomada de risco calculado');
        return areas;
    }

    /**
     * Save profile as YAML
     */
    saveProfileYAML(personId, profile) {
        const yamlFile = path.join(this.getProfileDir(personId), 'profile.yaml');
        const yaml_content = yaml.dump(profile, { lineWidth: -1 });
        fs.writeFileSync(yamlFile, yaml_content, 'utf8');
    }

    /**
     * Save profile as Markdown
     */
    saveProfileMarkdown(personId, profile) {
        const mdFile = path.join(this.getProfileDir(personId), 'profile.md');
        const disc = profile.disc;
        const mbti = profile.mbti;
        const enn = profile.enneagram;

        const md = `# ${profile.name} - Behavioral Profile

**Role:** ${profile.role}
**First Seen:** ${new Date(profile.firstSeen).toLocaleDateString()}
**Last Updated:** ${new Date(profile.lastUpdated).toLocaleDateString()}
**Sessions:** ${profile.sessionCount}

## Personality Assessment

### DISC: Type ${disc.primaryStyle}
- Dominance: ${disc.dominance}%
- Influence: ${disc.influence}%
- Steadiness: ${disc.steadiness}%
- Conscientiousness: ${disc.conscientiousness}%

### MBTI: ${mbti.type || 'Not yet determined'}

### Enneagram: Type ${enn.primaryType || 'Not yet determined'}

## Relationship Strategy

### How to Communicate
${profile.relationshipInsights.howToCommunicate}

### How to Connect
${profile.relationshipInsights.howToConnect}

### How to Deepen Relationship
${profile.relationshipInsights.howToDeepen}

## Core Patterns

**Strengths:** ${profile.relationshipInsights.strengths.join(', ') || 'N/A'}

**Motivations:** ${profile.relationshipInsights.motivations.join(', ')}

**Stressors:** ${profile.relationshipInsights.stressors.join(', ')}

---
*Generated: ${new Date().toISOString()}*
`;

        fs.writeFileSync(mdFile, md, 'utf8');
    }

    /**
     * Save history entry
     */
    saveHistoryEntry(personId, entry) {
        const historyFile = path.join(this.getProfileDir(personId), 'history', `${new Date().toISOString().split('T')[0]}.yaml`);
        fs.writeFileSync(historyFile, yaml.dump(entry), 'utf8');
    }

    /**
     * List all profiles
     */
    listProfiles() {
        const profiles = [];
        const files = fs.readdirSync(this.profilesDir);

        for (const file of files) {
            const dir = path.join(this.profilesDir, file);
            if (fs.statSync(dir).isDirectory()) {
                const profile = this.loadProfile(file);
                if (profile) {
                    profiles.push({
                        id: file,
                        name: profile.name,
                        sessions: profile.sessionCount,
                        primaryStyle: profile.disc.primaryStyle
                    });
                }
            }
        }

        return profiles;
    }
}

// CLI
async function main() {
    const cmd = process.argv[2];
    const profilesDir = process.argv[3] || './data/profiles';
    const manager = new ProfileManager(profilesDir);

    if (!cmd) {
        console.log('Usage: node profile-manager.js <command> [args]');
        console.log('Commands:');
        console.log('  create <name> [role]     - Create new profile');
        console.log('  list                     - List all profiles');
        console.log('  load <personId>          - Load profile');
        process.exit(1);
    }

    switch (cmd) {
        case 'create':
            if (!process.argv[3]) {
                console.error('Name required');
                process.exit(1);
            }
            const name = process.argv[3];
            const role = process.argv[4] || 'colleague';
            manager.createProfile(name, role);
            break;

        case 'list':
            const profiles = manager.listProfiles();
            console.log('\nProfiles:');
            profiles.forEach(p => {
                console.log(`  ${p.name} (${p.id}) - ${p.sessions} sessions, Type ${p.primaryStyle}`);
            });
            break;

        case 'load':
            if (!process.argv[3]) {
                console.error('PersonId required');
                process.exit(1);
            }
            const profile = manager.loadProfile(process.argv[3]);
            if (profile) {
                console.log(JSON.stringify(profile, null, 2));
            } else {
                console.error('Profile not found');
            }
            break;

        default:
            console.error(`Unknown command: ${cmd}`);
            process.exit(1);
    }
}

if (require.main === module) {
    main().catch(err => {
        console.error('Error:', err);
        process.exit(1);
    });
}

module.exports = { ProfileManager };
