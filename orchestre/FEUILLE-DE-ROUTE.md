# Feuille de route de Ralenti

Une page pour savoir ce qui est en cours, ce qui attend l'utilisateur, ce qui est prévu et ce qui
vient d'être fait, tous agents confondus.

**Règles de tenue :**
- Mise à jour à chaque étape qui commence ou qui finit.
- Les agents signalent leurs étapes avec `hc send`.
- Le détail reste dans les propositions (`perimetre/propositions/`), les études et les commits.
  Ici, une ligne par sujet et un lien.

Dernière mise à jour : 10 décembre 2026, par l'orchestrateur (t1z).

## En attente de l'utilisateur
| Sujet | Ce qu'il faut | Depuis | Détail |
|---|---|---|---|
| Recours Proton | envoyer le texte final à partners@proton.me | 10 déc. | `perimetre/propositions/2026-12-09-affiliation-proton.md` |
| Étude juridique (forme de l'entreprise, domiciliation) | la faire maintenant, ou après la réponse de Proton | 10 déc. | — |
| Store Samsung | forme de l'entreprise, compte Seller Office, sauvegarde du certificat d'auteur, écran VPN dans la version store | 9 déc. | `perimetre/propositions/2026-12-09-store-samsung.md` |
| CLAUDE.md | la ligne « un seul émulateur à la fois, Android ou Tizen » | 9 déc. | — |

## En cours
| Sujet | Qui | État |
|---|---|---|
| Japonais dans l'appli (ja) | android, web | le site est en japonais ; Android : prochaine étape, avec la police Noto Sans JP, dans la version de test 0.15.0-test.1 ; android prévient web quand values-ja est sur main ; web : à confirmer |
| Néerlandais, turc, grec dans l'appli (nl, tr, el) | android, web | le site est traduit ; Android : pas commencés, à faire avec ja dans 0.15.0-test.1 ; web : à confirmer |

## Prévu
| Quand | Sujet | Qui | Détail |
|---|---|---|---|
| après 0.15.0-test.1 | score de chaque match dans le feed, seulement quand il est sûr (source : football-data), demandé par web et ux | android | — |
| mi-décembre | calendriers Liga MX Clausura 2027 et LPF Apertura 2027 | périmètre | `perimetre/calendriers/2026-27.json` |
| semaine du 14 déc. | refaire l'étude de trafic | périmètre | `perimetre/etudes/2026-12-09-trafic.md` |
| à fixer | prise de contact avec Wiloo (Ligue des champions visible en France) | utilisateur | `perimetre/propositions/2026-12-09-c1-en-france.md` |
| après le japonais | arabe (ar, de droite à gauche), pour la Saudi Pro League | android, web | `perimetre/AJOUTS.md`, étape 6 |
| après Proton | autres affiliations : Surfshark, NordVPN, ExpressVPN | périmètre, puis l'utilisateur | `perimetre/propositions/2026-12-09-affiliation-proton.md` |
| février 2027 | K League 1, et le coréen (ko) | périmètre, puis android et web | `perimetre/propositions/2026-12-09-japon-coree.md` |
| février 2027 | Eliteserien (Norvège), qui reprend en mars | périmètre | — |
| à décider | prochains championnats : Écosse, Autriche, Croatie, Tchéquie, Hongrie | utilisateur | `perimetre/propositions/2026-12-09-uefa-11-20.md` |

## Fait récemment
| Date | Quoi |
|---|---|
| 10 déc. | Heures de coup d'envoi de la J1 dans le feed (champ kickoff, 37 matchs), lues une fois par jour sur data.j-league.or.jp |
| 10 déc. | Version 0.14.0 publique : J1 League dans Scout |
| 10 déc. | Site : page VPN, pages « ce qu'on voit depuis ton pays » (30 pays), mentions légales, confidentialité et à propos, en 13 langues |
| 9 déc. | Analyse du refus de Proton, plan de recours, liste de contrôle pour les affiliations |
| 9 déc. | Ligue des champions visible en France grâce aux chaînes officielles des clubs (15 chaînes) |
| 9 déc. | Pro League (Belgique) et Super League (Grèce) ; site en néerlandais, turc et grec |
| 9 déc. | Canal de test, accord de l'utilisateur avant chaque version publique, page des nouveautés |
| 9 déc. | Études : store Samsung, indice UEFA, championnats classés 11 à 20, Qatar, Japon et Corée |
