# Expertise Travaux

Site statique de mise en relation pour les travaux en Île-de-France. Les trois formulaires préparent un e-mail local. Les pièces jointes sont ajoutées par l’expéditeur dans sa messagerie. Aucun compte, logiciel de mesure d’audience ou service de paiement n’est intégré.

## Développement

Python 3, sans dépendance de construction. Depuis la racine du dépôt :

```sh
python3 build.py
python3 -m http.server 8000 --directory public
```

Ouvrir http://localhost:8000. Le contenu métier et les départements sont dans `catalog.py`. Les coordonnées et les mentions propres à l’exploitation sont dans `config.json`.

## Publication

1. Confirmer le destinataire des devis et le numéro professionnel. Les adresses de contact et de candidature pointent actuellement vers `expertise-travaux@diaghunter.com`.
2. Compléter les coordonnées de l’hébergeur, les durées réellement appliquées aux demandes et les coordonnées du médiateur applicable à l’activité. Les pages sont en `noindex` jusqu’à ce que ces informations et le téléphone soient renseignés.
3. Construire, puis déposer le **contenu** de `public/` dans un répertoire web IONOS dédié. Le workflow GitHub dépose aussi une archive statique téléchargeable dans Actions. Associer le domaine à ce répertoire depuis IONOS et activer le certificat HTTPS. Le domaine ASCII est `xn--travaux-rnovation-entretien-joc.fr`.
4. Si l’hébergement est ailleurs, ajouter d’abord les domaines racine et www sur l’hébergeur, reprendre les cibles DNS affichées par celui-ci, puis modifier les enregistrements web dans IONOS. Conserver les entrées de messagerie (MX, SPF, DKIM, DMARC, autodiscover). Configurer la redirection permanente de www vers le domaine racine.
5. Contrôler depuis un téléphone l’ouverture du brouillon et les pièces jointes, puis vérifier un envoi réellement reçu. Contrôler HTTPS, la redirection www, `robots.txt`, `sitemap.xml` et les URL canoniques avant soumission du sitemap à Google Search Console.

La configuration Vercel est incluse pour un espace autorisé à héberger un site commercial. Le plan Hobby est destiné aux usages personnels non commerciaux.

## Recherche SEO

Les expressions suivantes ont été examinées dans les résultats publics, avec une lecture de l’intention et du type de pages affichées. Les résultats observés ne mesurent pas la demande mensuelle en Île-de-France.

| Intention | Expressions examinées | Entrée |
| --- | --- | --- |
| Rénover un logement | devis rénovation appartement Paris, rénovation appartement Paris prix au m², rénovation tous corps d’état Île-de-France | Accueil et rénovation complète |
| Refaire une pièce | devis rénovation salle de bain, devis rénovation cuisine | Salle de bain et cuisine |
| Rénover l’enveloppe | devis isolation thermique extérieure, étanchéité toiture terrasse devis Île-de-France, devis réfection toiture | Isolation extérieure, couverture, toiture-terrasse |
| Mettre à jour les équipements | rénovation électrique appartement, remplacement chaudière devis, travaux plomberie | Électricité, chauffage, plomberie |
| Entretenir un patrimoine | entretien immeuble syndic devis, travaux parties communes, rénovation locative | Gestionnaires, entretien d’immeuble |
| Affiner par zone | devis travaux Paris et les sept autres départements | Zone d’intervention et pages de préparation du dossier |

Pour quantifier, importer cette liste dans le Planificateur de mots-clés de Google Ads, cibler l’Île-de-France, choisir le français et le réseau Google, relever la période, puis comparer les variantes proches. Après une période d’indexation, les impressions du site en Search Console serviront à orienter les ajustements.

Sources consultées :

- [Google Search Central — Images](https://developers.google.com/search/docs/appearance/google-images)
- [Google Search Central — Recherche générative](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)
- [Google Search Central — Pages satellites](https://developers.google.com/search/docs/essentials/spam-policies)
- [Google Ads — Définition des volumes et prévisions](https://support.google.com/google-ads/answer/3022575/about-keyword-planner-forecasts)
- [Travaux Clair — Exemple de résultat pour rénovation d’appartement à Paris](https://travauxclair.fr/guides/renovation-appartement-paris-prix)
- [Harmonie — Exemple de formulaire syndic, façade et étanchéité](https://www.harmonie.fr/demande-de-devis/)
- [N.R. Couverture — Exemple de résultat pour toiture-terrasse francilienne](https://nrcouverture.com/blog/etancheite-toiture-terrasse-toit-plat-prix-solutions-ile-de-france-2026)
- [CNIL — Mentions d’information](https://www.cnil.fr/fr/exemples-de-formulaire-de-collecte-de-donnees-caractere-personnel)
- [Service Public — Mentions obligatoires](https://entreprendre.service-public.gouv.fr/vosdroits/F37351)
