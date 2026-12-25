# Panneau « Réseaux » de l'admin : maquette (25 déc. 2026)

Décision de l'utilisateur, 25 déc., relayée par l'orchestre (t1z) : « Q1) c'est un problème récurrent à régler. demande à UX de construire un panneau admin pour les réseaux sociaux (pour suivre les métriques d'engagement) mais aussi pour pouvoir poster sur X à l'avenir. »

Artifact : https://claude.ai/artifact/A9DUCvDAH59wZVLoxQWave. Page : `index.html`. Captures : `reseaux-1280.png`, `reseaux-390.png`. Tous les chiffres sont inventés ; seuls le motif et l'heure de l'arrêt de Threads sont vrais (branche state, publique).

- Une pastille **Réseaux** dans Chiffres. Un compte arrêté monte en rouge dans Aujourd'hui.
- « Relancer Threads » envoie la décision comme « Répondre » ; android pose THREADS_RESTART. Pas de clé dans l'admin.
- X : des brouillons écrits par ux dans le style de l'utilisateur, vers une page de match, sans score ; « Ouvrir dans X » ouvre le lien de publication pré-remplie d'X ; il poste lui-même, puis répond « Publié ? Oui / Non ». Pas d'API X (payante), donc pas de vues ni de j'aime d'X ; on compte les visites qui arrivent depuis X.
- Threads : vues et interactions par message (API Threads, gratuite, permission des statistiques du jeton), abonnés, visites amenées (comptées chez nous).
- La règle d'arrêt moins cassante est d'android (branche threads-reprise a5851fc4), sa reprise demande son propre oui.

L'utilisateur, 25 déc. (relayé par l'orchestre) : « Q2) oui, ça me va. » Confié à web (t17).
