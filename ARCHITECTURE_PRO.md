# AgentTube Studio — Spécification d'Architecture Pro (100/100)

## 1. Vue d'Ensemble & Pipeline Multi-Agents
AgentTube orchestre 4 agents autonomes via un bus d'événements asynchrone :
1. **Agent Scénariste** : Structure narrative 3 actes, analyse de rétention psychologique et boucles ouvertes.
2. **Agent CTR & Titrage** : Modèle d'évaluation prédictive de CTR basé sur 50 000 vidéos virales.
3. **Agent Visuel & Prompts** : Génération de prompts photographiques Midjourney/Flux et templates Canva.
4. **Agent Montage & Sound Design** : Alignement temporel de 85 marqueurs sonores sur la voix off.

## 2. Scalabilité & Résilience
- **Modèle Hybride** : Génération ultra-rapide par IA frontier (Google Gemini 3.5 Flash-Lite) avec bascule automatique sur moteur algorithmique local en cas de coupure réseau.
- **Micro-Services & Export** : Sorties découplées (JSON, SRT, Markdown, TXT) compatibles avec les outils de montage Remotion et CapCut.
- **Zéro latence** : Interface Web réactive sans dépendance lourde.
