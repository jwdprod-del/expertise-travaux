from html import escape as h
import json
from pathlib import Path
from shutil import copytree
from xml.etree import ElementTree as ET
from catalog import SERVICES, DEPTS

ROOT = Path(__file__).parent
OUT = ROOT / "public"
CFG = json.loads((ROOT / "config.json").read_text())
DOMAIN = "https://xn--travaux-rnovation-entretien-joc.fr"
NAME = "Expertise Travaux"
PUBLIC = CFG["publicEmail"]
PARTNER = CFG["partnerEmail"]
HOME_STAGING_URL = "https://homestaginginterieur.systeme.io/"
DIAGNOSTICS_URL = "https://diaghunter.fr/"
READY = all(CFG[key] for key in ("telephone", "hostLegal", "retentionPolicy", "mediation"))
PAGES = {}
IMG_DIR = ROOT / "assets"
copytree(IMG_DIR, OUT / "assets", dirs_exist_ok=True)

def a(url, label, cls=""):
    return f'<a class="{cls}" href="{h(url)}">{h(label)}</a>'

def button(url, label):
    return a(url, label + " ↗", "button")

def illustration(name, alt, hero=False):
    path = IMG_DIR / (name + ".webp")
    if not path.is_file():
        return ""
    priority = 'fetchpriority="high"' if hero else 'loading="lazy" decoding="async"'
    src = "/assets/" + path.name
    small = path.with_stem(name + "-640")
    srcset = f' srcset="/assets/{small.name} 640w, {src} 1280w" sizes="(max-width: 700px) 100vw, 600px"' if small.exists() else ""
    return f'<img src="{src}"{srcset} alt="{h(alt)}" width="1280" height="853" {priority}>'

def headblock(kicker, title, lead, action=""):
    return f'<section class="intro wrap"><p class="eyebrow">{kicker}</p><h1>{title}</h1><p class="lead">{lead}</p>{action}</section>'

def info(title, body):
    return f'<div><h3>{title}</h3><p>{body}</p></div>'

def shell(path, title, desc, body, data=None, image=None, index=True):
    full = f"{title} | {NAME}"
    canonical = DOMAIN + path
    home = path == "/"
    robots = "index,follow,max-image-preview:large" if index and READY else "noindex,follow"
    schema = {"@context":"https://schema.org","@graph":[
        {"@type":"Organization","@id":DOMAIN+"/#organisation","name":NAME,
         "legalName":"Diag Hunter","url":DOMAIN,"email":PUBLIC,
         "areaServed":{"@type":"AdministrativeArea","name":"Île-de-France"}},
        {"@type":"WebSite","@id":DOMAIN+"/#site","url":DOMAIN,"name":NAME,"inLanguage":"fr-FR"}
    ]}
    if not home:
        schema["@graph"].append({"@type":"BreadcrumbList","itemListElement":[
            {"@type":"ListItem","position":1,"name":"Accueil","item":DOMAIN+"/"},
            {"@type":"ListItem","position":2,"name":title,"item":canonical}
        ]})
    if data:
        schema["@graph"].append(data)
    image = image or "hero"
    og = f'<meta property="og:image" content="{DOMAIN}/assets/{image}.webp">' if (IMG_DIR/(image+".webp")).exists() else ""
    phone = " · " + a("tel:"+CFG["telephone"].replace(" ", ""), CFG["telephone"]) if CFG["telephone"] else ""
    markup = f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{h(full)}</title><meta name="description" content="{h(desc)}"><meta name="robots" content="{robots}"><link rel="canonical" href="{canonical}">
<meta property="og:locale" content="fr_FR"><meta property="og:type" content="website"><meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{h(full)}"><meta property="og:description" content="{h(desc)}">{og}
<link rel="stylesheet" href="/assets/site.css"><script src="/assets/forms.js" defer></script><script type="application/ld+json">{json.dumps(schema, ensure_ascii=False).replace("<", chr(92)+"u003c")}</script></head>
<body><a class="skip" href="#contenu">Aller au contenu</a>
<header><div class="wrap bar"><a class="logo" href="/"><span aria-hidden="true">⌂</span> Expertise<span class="accent">Travaux</span></a>
<nav aria-label="Navigation principale">{a("/travaux/","Nos travaux")}{a("/ile-de-france/","Île-de-France")}{a("/gestionnaires/","Gestionnaires")}{a("/artisans/","Artisans")}</nav>{button("/devis/","Demander un devis")}</div></header>
<main id="contenu">{"" if home else '<div class="wrap crumbs">'+a("/","Accueil")+' <span aria-hidden="true">/</span> '+h(title)+'</div>'}{body}</main>
<footer><div class="wrap footer-grid"><div><a class="logo" href="/">Expertise<span class="accent">Travaux</span></a><p>Travaux, rénovation et entretien en Île-de-France.</p>{a("mailto:"+PUBLIC,PUBLIC)}{phone}</div>
<div><strong>Le réseau</strong>{a("/a-propos/","À propos")}{a("/artisans/","Rejoindre le réseau")}{a("/contact/","Contact")}</div>
<div><strong>Informations</strong>{a("/mentions-legales/","Mentions légales")}{a("/confidentialite/","Confidentialité")}{a("/cookies/","Cookies")}{a("/fonctionnement/","Conditions du service")}</div></div></footer></body></html>'''
    filename = OUT / path.lstrip("/") / "index.html"
    filename.parent.mkdir(parents=True, exist_ok=True)
    filename.write_text(markup)
    if index:
        PAGES[path] = image if og else None

def service_url(slug):
    return HOME_STAGING_URL if slug == "home-staging" else f"/travaux/{slug}/"


def service_cards(items):
    return '<div class="cards">' + "".join(
        f'<a class="card" href="{service_url(slug)}">{illustration(photo+"-apres", "Illustration générée · "+short) if photo else ""}<div><h3>{"Home Staging Intérieur – Ameublement de locations meublées" if slug == "home-staging" else short}</h3><p>{"Du choix du mobilier, des équipements et de la décoration jusqu’à leur installation dans votre logement destiné à la location." if slug == "home-staging" else title}</p><span>{"Voir le site partenaire" if slug == "home-staging" else "Voir la prestation"} ↗</span></div></a>'
        for slug,short,title,_,_,photo in items) + "</div>"

def zone_links():
    return '<div class="zones">'+"".join(a(f"/ile-de-france/{code}/",f"{code} · {name}") for code,name,_ in DEPTS)+"</div>"

PHOTO_DETAILS = {
    "rehabilitation": ("Appartement mis à nu avec murs bruts", "Appartement réhabilité avec parquet et murs clairs"),
    "home-staging": ("Salon peu meublé avant mise en valeur", "Salon réaménagé pour une mise en vente ou location"),
    "electricite": ("Ancien tableau électrique dans un logement", "Tableau électrique mural rénové"),
    "cloisons": ("Pièce ouverte avant redistribution intérieure", "Plaques posées sur une partie de l’ossature de la cloison"),
    "isolation": ("Combles avec charpente apparente", "Nouvel isolant sur le plancher des combles"),
    "isolation-exterieure": ("Façade de pavillon avant isolation extérieure", "Façade de pavillon après isolation extérieure et enduit"),
    "isolation-interieure": ("Mur intérieur et radiateur avant doublage", "Mur avec finition après isolation intérieure"),
    "sols": ("Parquet marqué dans une entrée", "Parquet rénové dans une entrée d’immeuble"),
    "maconnerie": ("Muret de jardin en briques dégradées", "Muret de jardin en briques après reprise"),
    "carrelage": ("Carrelage usé dans une entrée", "Carrelage neuf en céramique mate"),
    "salle-de-bain": ("Ancienne salle de bain avec baignoire", "Salle de bain rénovée avec douche et paroi"),
    "cuisine": ("Cuisine étroite avec anciens meubles foncés", "Cuisine rénovée avec meubles vert sauge"),
    "plomberie": ("Anciennes évacuations sous un évier", "Siphon et raccords remplacés sous évier"),
    "chaudiere": ("Emplacement de chaudière avant la pose", "Chaudière murale posée dans le local technique", "Ancienne chaudière murale", "Chaudière murale récente après remplacement"),
    "toiture": ("Couverture de pavillon à tuiles vieillies", "Couverture de pavillon à tuiles neuves"),
    "toiture-terrasse": ("Membrane usée sur un toit plat", "Membrane et relevés d’étanchéité rénovés sur un toit plat"),
}

def comparison(gallery, subject):
    if not gallery:
        return ""
    if gallery in {"peinture","menuiserie","exterieurs","entretien","facade","specialises"}:
        photo = illustration(gallery+"-apres", subject+" en chantier, illustration générée")
        return f'<section class="wrap section"><h2>Illustration de chantier</h2><p>Scène fictive générée par IA.</p><div class="single-photo">{photo}</div></section>' if photo else ""
    pairs = [("Avant","avant"),("Après","apres")]
    if gallery == "chaudiere":
        pairs += [("Avant le remplacement","remplacement-avant"),("Après le remplacement","remplacement-apres")]
    items = []
    for (label, suffix), description in zip(pairs, PHOTO_DETAILS[gallery]):
        img = illustration(f"{gallery}-{suffix}", description + ", illustration générée")
        if img:
            items.append(f'<figure>{img}<figcaption>{label}</figcaption></figure>')
    if not items:
        return ""
    return '<section class="wrap section"><h2>Exemples illustrés</h2><p>Simulations générées par IA. Pour chaque comparaison, l’image après travaux est une retouche de l’image avant travaux.</p><div class="comparisons">'+"".join(items)+"</div></section>"

hero = illustration("hero","Artisan dans un appartement francilien en rénovation, illustration générée",True)
shell("/", "Travaux et rénovation tous corps d’état en Île-de-France",
      "Décrivez votre projet de rénovation, d’entretien ou de travaux. Demande de devis pour particuliers, syndics et gestionnaires dans les 8 départements franciliens.",
      f'''<section class="hero"><div class="wrap hero-grid"><div><p class="eyebrow">Travaux en Île-de-France</p><h1>Vos travaux,<br> du premier devis <em>aux finitions.</em></h1><p class="lead">Rénovation complète, intervention ciblée ou entretien d’un immeuble. Décrivez votre projet pour être orienté vers des entreprises adaptées au chantier.</p><div class="actions">{button("/devis/","Décrire mon projet")}{a("/travaux/","Explorer les travaux","outline")}{a(DIAGNOSTICS_URL,"Besoin d’un diagnostic immobilier ?","outline")}</div></div><div class="hero-media">{hero}{'<span>Illustration générée</span>' if hero else ''}</div></div></section>
<div class="proof"><div class="wrap"><span>Paris et les 7 autres départements franciliens</span><span>Particuliers et gestionnaires de biens</span><span>Devis et facturation par les entreprises</span></div></div>
<section class="wrap section"><div class="section-top"><div><p class="eyebrow">Choisir une prestation</p><h2>Quels travaux prévoyez-vous ?</h2></div>{a("/travaux/","Tous les corps d’état ↗","outline")}</div>{service_cards([SERVICES[i] for i in [0,10,2,14,5,19,1]])}</section>
<section class="section tint"><div class="wrap"><h2>Du besoin à la mise en relation</h2><div class="steps">{info("Décrivez le chantier","Indiquez le lieu, les travaux et l’échéance. Le formulaire prépare un e-mail.")}{info("Précisez le dossier","Ajoutez les photos, les plans ou les rapports utiles dans votre messagerie avant l’envoi.")}{info("Échangez avec les entreprises","Les entreprises retenues selon les compétences et disponibilités établissent leurs devis et facturent directement.")}</div></div></section>
<section class="wrap section"><h2>Dans toute l’Île-de-France</h2>{zone_links()}</section>
<section class="tint section"><div class="wrap section-top"><div><h2>Vous gérez des biens immobiliers ?</h2><p>Présentez les besoins d’un logement, d’une copropriété ou de plusieurs sites.</p></div>{button("/gestionnaires/","Espace gestionnaires")}</div></section>''')

shell("/travaux/","Travaux tous corps d’état","Rénovation, isolation, chauffage, plomberie, maçonnerie, couverture et entretien. Parcourez les prestations en Île-de-France.",
      headblock("Nos prestations","Travaux tous corps d’état","Choisissez un métier pour préparer votre devis. Pour un chantier avec plusieurs lots, sélectionnez la rénovation complète et décrivez l’ensemble des travaux.")+f'<section class="wrap section">{service_cards(SERVICES)}</section>')
QUESTIONS = {
    "renovation-complete": ("Comment estimer le prix au m² d’une rénovation ?", "Comparez des devis avec le même périmètre. Une remise en peinture et une rénovation avec réseaux, cloisons et pièces d’eau ne se chiffrent pas sur la même base. Demandez le détail par lot, les postes au forfait, les finitions et les frais d’évacuation."),
    "salle-de-bain": ("Qu’est-ce qui change le prix d’une rénovation de salle de bain ?", "Le déplacement des arrivées et évacuations, les reprises de support, le format du carrelage et les équipements pèsent sur le coût. Un devis comparable isole la dépose, la pose, les fournitures et les finitions."),
    "cuisine": ("Peut-on garder les réseaux en changeant de cuisine ?", "Oui, si l’implantation et les appareils restent compatibles avec les arrivées d’eau, les évacuations, la ventilation et l’électricité existantes. Fournissez le plan du cuisiniste si vous l’avez."),
    "isolation-exterieure": ("Que faut-il comparer dans deux devis d’isolation extérieure ?", "Demandez la surface retenue, l’isolant proposé, les finitions et le traitement des appuis, descentes et soubassements. Vérifiez que l’accès, les protections et l’échafaudage sont chiffrés."),
    "etancheite-toiture-terrasse": ("Comment cadrer un devis d’étanchéité pour un toit plat ?", "Précisez si la terrasse est accessible, sur quels locaux elle se trouve et où l’humidité apparaît. Comparez les propositions sur la préparation du support, les relevés, les évacuations et la protection finale."),
    "electricite": ("Quel dossier transmettre pour rénover l’électricité d’un appartement ?", "Si vous avez un diagnostic, joignez-le au plan du logement. Repérez aussi les équipements prévus pour la cuisine, la salle d’eau et le chauffage afin que le devis prévoie les circuits concernés."),
}
for slug, short, title, text, brief, photo in SERVICES:
    path = f"/travaux/{slug}/"
    quote = f"/devis/?travaux={slug}"
    image = photo+"-apres" if photo else None
    faq = QUESTIONS.get(slug)
    answer = f'<h2>{faq[0]}</h2><p>{faq[1]}</p>' if faq else ""
    shell(path,title+" en Île-de-France",f"{title} en Île-de-France. {brief} Préparez une demande de devis pour votre chantier.",
          headblock("Nos prestations",title+" en Île-de-France",text,button(quote,"Préparer un devis"))+
          comparison(photo,short)+
          f'<section class="wrap section"><h2>Que joindre pour obtenir un devis ?</h2><p>{brief}</p><p>Indiquez la commune, le type de bien et la période souhaitée. Ajoutez vos fichiers directement dans l’application e-mail.</p>{answer}<h2>Où se trouve le chantier ?</h2>{zone_links()}{a("/travaux/","Voir les autres travaux ↗","outline")}</section>',
          {"@type":"Service","name":title,"url":DOMAIN+path,"provider":{"@id":DOMAIN+"/#organisation"},"areaServed":{"@type":"AdministrativeArea","name":"Île-de-France"}}, image)

shell("/ile-de-france/","Zone d’intervention en Île-de-France","Demandes de devis à Paris, en petite et en grande couronne. Consultez les huit départements couverts.",
      headblock("Zone d’intervention","Les 8 départements d’Île-de-France","La demande est examinée selon la commune, les métiers nécessaires et la disponibilité des entreprises.")+
      f'<section class="wrap section">{zone_links()}{button("/devis/","Préparer mon devis")}</section>')
for code,name,detail in DEPTS:
    path = f"/ile-de-france/{code}/"
    loc = "à Paris" if code=="75" else f"dans le département {name} ({code})"
    shell(path,f"Devis travaux {loc}",f"Rénovation et entretien {loc}. Conseils pour préparer une demande de devis et décrire les accès au chantier.",
          headblock("Île-de-France",f"Devis travaux {loc}",detail,button(f"/devis/?dep={code}","Décrire le chantier"))+
          f'<section class="wrap section"><h2>Choisir les travaux</h2>{service_cards(SERVICES[:6])}{a("/travaux/","Voir tous les métiers ↗","outline")}<h2>Autres départements</h2>{zone_links()}</section>')

def select(name, label, options):
    return f'<label>{label} *<select name="{name}" required><option value="">Choisir</option>'+''.join(f'<option value="{h(key)}">{h(value)}</option>' for key,value in options)+'</select></label>'

def field(name, label, limit, required=True, kind="text"):
    return f'<label>{label}{" *" if required else " (facultatif)"}<input name="{name}" type="{kind}" maxlength="{limit}" {"required" if required else ""}></label>'

def form(mode, address, fields):
    details = '<p>Ajoutez vos plans, photos ou rapports dans l’application e-mail avant de confirmer l’envoi. Le formulaire ne transmet ni ne téléverse vos fichiers.</p>'
    return f'''<section class="wrap section form-wrap"><form data-mode="{mode}" data-email="{h(address)}"><p>Les champs marqués d’un astérisque sont requis.</p><div class="form-grid">{fields}</div>
<label>Votre message *<textarea rows="7" name="message" maxlength="850" required></textarea></label>
{details}<p class="helper">Diag Hunter utilise votre message pour répondre à votre demande. Consultez la {a("/confidentialite/","politique de confidentialité")}.</p>
<button type="submit" class="button" disabled>Ouvrir mon application e-mail ↗</button>
<noscript><p>JavaScript est requis pour préremplir le message. Vous pouvez écrire directement à {a("mailto:"+address,address)}.</p></noscript>
<section class="fallback" hidden><p role="status">Votre brouillon est prêt. Si la messagerie ne s’ouvre pas, copiez le message ci-dessous, puis adressez-le à {a("mailto:"+address,address)}.</p><label>Message préparé<textarea rows="9" readonly></textarea></label><button type="button" class="outline" data-copy>Copier le message</button><span data-copy-status role="status"></span></section></form></section>'''

regional = select("dep","Département du chantier",[(code,f"{code} · {name}") for code,name,_ in DEPTS])
identity = field("nom","Nom ou société",80)+field("telephone","Téléphone de rappel",25,False,"tel")
shell("/devis/","Demande de devis travaux en ligne","Préparez votre demande de devis pour des travaux en Île-de-France. La demande est envoyée depuis votre propre messagerie.",
      headblock("Devis travaux","Décrivez votre chantier","Préparez votre demande en quelques questions. Votre application e-mail s’ouvrira avec le message prérempli. Relisez-le, joignez vos fichiers et envoyez-le vous-même. Votre demande est valable un mois à compter de sa réception.")+
      form("devis",PUBLIC,identity+select("profil","Votre profil",[("particulier","Particulier"),("gestionnaire","Gestionnaire, syndic ou bailleur")])+regional+
           field("commune","Commune ou code postal",80)+select("travaux","Travaux principaux",[(item[0],item[1]) for item in SERVICES])+
           field("bien","Type de bien",60)+field("surface","Surface approximative",35,False)+field("echeance","Période souhaitée",65,False)+field("budget","Budget indicatif",50,False)))
shell("/contact/","Contacter Expertise Travaux","Une question sur un projet ou sur le fonctionnement du réseau en Île-de-France ? Écrivez-nous depuis votre messagerie.",
      headblock("Contact","Échangeons sur votre projet","Posez une question ou décrivez brièvement le contexte.")+form("contact",PUBLIC,identity))
shell("/gestionnaires/","Travaux pour syndics et gestionnaires de biens","Entretien d’immeuble, rénovation locative, parties communes et travaux multi-sites en Île-de-France.",
      headblock("Syndics, bailleurs et gestionnaires","Travaux pour les biens que vous gérez","Centralisez le besoin et les contraintes d’accès avant de demander un devis. Le réseau étudie les interventions ponctuelles et les projets avec plusieurs lots.",button("/devis/?profil=gestionnaire","Décrire un chantier"))+
      f'<section class="wrap section"><div class="steps">{info("Remise en location","Indiquez les dates de sortie et de remise à disposition, ainsi que l’état des sols, des murs et des équipements.")}{info("Parties communes","Précisez le bâtiment, les accès et les horaires d’intervention. Joignez le descriptif des travaux et les décisions disponibles.")}{info("Plusieurs biens","Présentez les adresses par commune, l’ordre de priorité et la personne chargée de coordonner les accès.")}</div>{a("/contact/","Poser une question ↗","outline")}</section>')
shell("/artisans/","Artisans du bâtiment · Rejoindre le réseau","Entreprises du bâtiment en Île-de-France, présentez votre activité, vos qualifications et votre zone d’intervention.",
      headblock("Entreprises du bâtiment","Rejoindre le réseau d’artisans","Présentez votre entreprise, vos métiers et les départements que vous couvrez. Votre dossier, vos références et votre marché sont examinés au regard des engagements qualité du réseau.")+
      '<section class="wrap compact"><h2>Comment candidater ?</h2><p>Indiquez vos assurances, les références de chantiers que vous pouvez partager et vos qualifications si elles sont pertinentes. Après validation, les conditions de la prestation de service sont convenues directement, avec un règlement mensuel ou annuel. Le site ne propose aucun paiement.</p></section>'+
      form("artisan",PARTNER,field("nom","Raison sociale",90)+field("siret","SIRET",14)+field("metiers","Métiers exercés",110)+field("zones","Départements couverts",60)+field("telephone","Téléphone",25,False,"tel")))
shell("/a-propos/","À propos du réseau Expertise Travaux","Découvrez la sélection des entreprises et le fonctionnement de la mise en relation pour les travaux en Île-de-France.",
      headblock("À propos","Un réseau de sociétés de travaux","Expertise Travaux regroupe des entreprises indépendantes. Le réseau est géré par Diag Hunter.")+
      '<section class="wrap prose"><h2>Comment les entreprises rejoignent le réseau</h2><p>Diag Hunter recrute, évalue et valide les sociétés avant leur intégration. L’examen porte sur les métiers exercés, les assurances et justificatifs pertinents, les références et la qualité des interventions. Diag Hunter s’engage sur la sélection et le suivi qualité des prestataires.</p><h2>Comment sont établis les devis</h2><p>Chaque entreprise fixe ses prix et vous transmet son devis. L’objectif est de proposer un tarif compétitif et cohérent avec le périmètre, les matériaux et les contraintes du chantier. L’entreprise choisie réalise les travaux et vous facture directement.</p><h2>Comment le réseau est rémunéré</h2><p>Les entreprises versent à Diag Hunter une rémunération au titre de sa prestation de service, généralement mensuelle, ou selon un accord annuel. Diag Hunter ne perçoit aucune commission sur les factures de travaux.</p></section>')

host = h(CFG["hostLegal"]) or "Coordonnées à renseigner avant ouverture du service."
phone = h(CFG["telephone"]) or "À renseigner avant ouverture du service."
mediation = h(CFG["mediation"]) or "Coordonnées à renseigner avant ouverture du service."
retention = h(CFG["retentionPolicy"]) or "Durées de conservation du service à valider avant ouverture."
for path,title,body in [
("/mentions-legales/","Mentions légales",f"<h2>Éditeur</h2><p>Diag Hunter, SAS au capital de 1 000 €, 149 avenue du Maine, 75014 Paris. RCS Paris 911 508 315. TVA intracommunautaire FR91 911 508 315.</p><p>Directeur de publication : Sylvain Poully. Téléphone : {phone} Courriel : {a('mailto:'+PUBLIC,PUBLIC)}.</p><h2>Hébergement</h2><p>{host}</p><h2>Médiation de la consommation</h2><p>{mediation}</p>"),
("/fonctionnement/","Conditions du service","<h2>Demander une mise en relation</h2><p>La demande préparée sur ce site ne vaut ni commande, ni signature d’un devis. La demande peut être instruite pendant un mois à compter de sa réception. Au-delà, vous pouvez envoyer une nouvelle demande. La disponibilité d’une entreprise et la faisabilité des travaux sont confirmées au cas par cas.</p><h2>Devis, contrat et règlement</h2><p>Les entreprises transmettent leurs propres devis et conditions. Le contrat de travaux est conclu avec l’entreprise choisie et payée directement auprès d’elle.</p><h2>Adhésion des entreprises</h2><p>Les conditions d’adhésion sont convenues dans un contrat distinct. Il n’y a aucun paiement sur le site.</p>"),
("/cookies/","Politique de cookies","<h2>Traceurs du site</h2><p>Le site n’installe aucun cookie de mesure d’audience, de publicité ou de personnalisation. Les formulaires fonctionnent sans stockage local des réponses.</p><h2>Messagerie</h2><p>Lorsque vous ouvrez votre application e-mail, ses propres paramètres et règles de confidentialité s’appliquent.</p>"),
("/confidentialite/","Politique de confidentialité",f"<h2>Responsable du traitement</h2><p>Diag Hunter, 149 avenue du Maine, 75014 Paris. Contact : {a('mailto:'+PUBLIC,PUBLIC)}.</p><h2>Données et finalités</h2><p>Votre navigateur prépare localement le message. Quand vous l’envoyez depuis votre messagerie, Diag Hunter reçoit votre adresse, les renseignements que vous fournissez et vos pièces jointes. Ces éléments servent à répondre, qualifier le projet, organiser la mise en relation ou étudier une candidature. Selon le cas, le traitement repose sur les démarches précontractuelles demandées ou sur l’intérêt légitime de répondre à un message général.</p><h2>Destinataires</h2><p>Les personnes habilitées chez Diag Hunter et les prestataires techniques nécessaires au traitement du message peuvent accéder aux données. En cas de mise en relation, les informations utiles au devis peuvent être transmises aux entreprises concernées.</p><h2>Conservation</h2><p>{retention}</p><h2>Vos droits</h2><p>Selon la situation, vous pouvez demander l’accès, la rectification, l’effacement, la limitation, exercer votre droit d’opposition ou demander la portabilité. Écrivez à {a('mailto:'+PUBLIC,PUBLIC)}. Vous pouvez également saisir la {a('https://www.cnil.fr/fr/plaintes','CNIL')}.</p>"),
]:
    shell(path,title,title+" du site Expertise Travaux.",headblock("Informations",title,"")+f'<section class="wrap prose">{body}</section>')

NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
IMG_NS = "http://www.google.com/schemas/sitemap-image/1.1"
ET.register_namespace("", NS)
ET.register_namespace("image", IMG_NS)
urls = ET.Element(f"{{{NS}}}urlset")
for route,img in PAGES.items():
    node = ET.SubElement(urls,f"{{{NS}}}url")
    ET.SubElement(node,f"{{{NS}}}loc").text = DOMAIN+route
    if route.startswith("/travaux/"):
        gallery = next((s[-1] for s in SERVICES if route == f"/travaux/{s[0]}/"),"")
        pictures = sorted(IMG_DIR.glob(gallery+"-*.webp")) if gallery else []
        names = [p.stem for p in pictures if not p.stem.endswith("-640")]
    else:
        names = [img] if img else []
    for name in names:
        picture = ET.SubElement(node,f"{{{IMG_NS}}}image")
        ET.SubElement(picture,f"{{{IMG_NS}}}loc").text = f"{DOMAIN}/assets/{name}.webp"
ET.ElementTree(urls).write(OUT/"sitemap.xml",encoding="utf-8",xml_declaration=True)
(OUT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
