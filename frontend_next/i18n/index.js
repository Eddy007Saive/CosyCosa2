import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

const resources = {
  fr: {
    translation: {
      nav: {
        home: "Accueil",
        services: "Nos services",
        servicesOwner: "Vous êtes propriétaire",
        servicesTraveler: "Vous êtes voyageur",
        sectors: "Secteurs",
        properties: "Nos Locations",
        conciergerie: "Conciergerie",
        about: "À propos",
        partners: "Carnet",
        blog: "Blog",
        contact: "Contact",
        book: "Réserver"
      },
      hero: {
        tagline: "PORTO-VECCHIO · CORSE DU SUD",
        title: "Votre Conciergerie à Porto-Vecchio, en Corse du Sud",
        subtitle: "Valoriser. Accueillir. Enchanter.",
        cta: "Prendre rendez-vous"
      },
      welcome: {
        tagline: "BIENVENUE",
        title: "Expert en Location Courte Durée à Porto-Vecchio",
        p1: "Cosy Casa vous propose ses services à Porto-Vecchio et dans tout le golfe pour déléguer en toute sérénité et valoriser pleinement votre bien.",
        p2: "Fini les tracas opérationnels, place à la tranquillité d’esprit. Votre logement est entre de bonnes mains, pour offrir à vos voyageurs une expérience fluide et sans souci"
      },
      owner: {
        tagline: "PROPRIÉTAIRES",
        title: "Vous êtes propriétaire",
        desc: "Libérez-vous des soucis liés à l'intendance de votre bien grâce à notre service de conciergerie.",
        desc2: "Notre méthodologie et nos outils professionnels vous garantissent une rentabilité maximum et une parfaite tranquillité d'esprit.",
        motto: "Ne rien faire… mais le faire bien !",
        services: {
          s1: "Trouver des locataires",
          s2: "Organiser le planning des réservations",
          s3: "Accueillir et servir les voyageurs",
          s4: "Entretenir votre logement",
          s5: "Palier aux imprévus"
        },
        cta: "Détails de nos services"
      },
      traveler: {
        tagline: "VOYAGEURS",
        title: "Vous êtes voyageur.",
        desc: "Explorez la facilité d'une réservation hors plateformes avec Cosy Casa.",
        desc2: "Notre gamme exclusive de logements vous propose une expérience de voyage sans souci.",
        desc3: "Laissez vous accueillir comme un invité et découvrez nos bonnes adresses, services et idées d'activités.",
        cta: "Découvrir nos biens"
      },
      testimonials: {
        title: "Témoignages",
        items: [
          { text: "Excellent contact, Julie est très professionnelle et soucieuse du détail. A recommander !", author: "Stéphane" },
          { text: "Magnifique, à l'écoute, conseil, prestation à la hauteur.", author: "Lilou" },
          { text: "Une collaboration fiable et efficace. Le fonctionnement est simple et l'accès à notre tableau de bord permet de suivre en temps réel l'activité de notre logement. Un revenu régulier, devenu passif grâce à Cosy Casa.", author: "Thomas" },
          { text: "Nous faisions les choses nous-mêmes et la location nous prenait un temps fou. Sans compter les désagréments et problèmes rencontrés. Depuis que nous avons confié notre logement à Cosy Casa, nous sommes libérés et ravis de la prise en main : Nos revenus ont augmentés en ne faisant plus rien.", author: "Marie Christine" },
          { text: "Nous avons fait appel à Julie pour la location estivale de notre bien. Très à l'écoute, disponible et fiable. Je recommande !", author: "Noemi" }
        ]
      },
      blog: {
        title: "Nos tendances",
        lecci: {
          title: "Conciergerie Cosy Casa à Lecci",
          excerpt: "Cosy Casa Conciergerie Lecci vous propose un accompagnement sur mesure pour la gestion locative de vos biens en courte durée."
        },
        pinarello: {
          title: "Conciergerie Cosy Casa à Pinarello",
          excerpt: "Cosy Casa Conciergerie Pinarello vous propose un accompagnement personnalisé pour simplifier la gestion locative de vos biens."
        },
        corse: {
          title: "Conciergerie Cosy Casa en Corse",
          excerpt: "Cosy Casa Conciergerie vous propose un accompagnement sur mesure pour la gestion locative de vos biens partout en Corse."
        }
      },
      search: {
        title: "Trouvez votre séjour idéal",
        checkIn: "Arrivée",
        checkOut: "Départ",
        guests: "Voyageurs",
        guest: "voyageur",
        guestsPlural: "voyageurs",
        search: "Rechercher",
        selectDate: "Sélectionner"
      },
      properties: {
        title: "Nos Locations",
        subtitle: "Logements disponibles à la location en Corse du Sud",
        filter: "Filtrer par catégorie",
        all: "Toutes",
        from: "À partir de",
        perNight: "/ nuit",
        beds: "chambres",
        baths: "salles de bain",
        guests: "voyageurs max",
        viewProperty: "Voir le bien",
        contactUs: "Nous contacter",
        showcase: "Sur demande"
      },
      categories: {
        title: "Notre Sélection",
        subtitle: "Nos logements en Corse du Sud",
        bedrooms_1_2: "1-2 Chambres",
        bedrooms_1_2_desc: "Idéal pour un couple ou une petite famille",
        bedrooms_3_4: "3-4 Chambres",
        bedrooms_3_4_desc: "Parfait pour les familles et groupes d'amis",
        bedrooms_5plus: "5+ Chambres",
        bedrooms_5plus_desc: "Pour les grands séjours en famille ou entre amis",
        vue_mer: "Vue Mer",
        vue_mer_desc: "Des panoramas à couper le souffle sur la Méditerranée",
        plage_a_pieds: "Plage à Pieds",
        plage_a_pieds_desc: "Accédez aux plus belles plages en quelques pas",
        pieds_dans_eau: "Pieds dans l'Eau",
        pieds_dans_eau_desc: "Le luxe ultime: la mer à vos pieds",
        capacity_2_4: "2-4 personnes",
        capacity_6_8: "6-8 personnes",
        capacity_10plus: "+ 10 pers"
      },
      property: {
        description: "Description",
        amenities: "Équipements",
        location: "Localisation",
        availability: "Disponibilité",
        bookNow: "Réserver maintenant",
        contactForInfo: "Contacter pour plus d'infos",
        priceFrom: "À partir de",
        perNight: "/ nuit",
        totalPrice: "Prix total",
        nights: "nuits",
        night: "nuit",
        selectDates: "Sélectionnez vos dates",
        guests: "Nombre de voyageurs"
      },
      booking: {
        title: "Finaliser votre réservation",
        summary: "Récapitulatif",
        yourInfo: "Vos informations",
        firstName: "Prénom",
        lastName: "Nom",
        email: "Email",
        phone: "Téléphone",
        specialRequests: "Demandes spéciales",
        confirm: "Confirmer la réservation",
        success: "Réservation confirmée!",
        successMsg: "Vous recevrez un email de confirmation sous peu.",
        acceptCgv: "J'ai lu et j'accepte les <cgv>Conditions Générales de Vente</cgv> et les <cancel>conditions d'annulation</cancel>.",
        contractNotice: "Le contrat de location est conclu avec GRAVITIMMO / FLUXIA, agent immobilier titulaire de la carte professionnelle G, mandaté par le propriétaire. Le paiement est encaissé par FLUXIA sur un compte séquestre. Le paiement de l'acompte vaut acceptation du contrat, des CGV et de l'inventaire.",
        consentRequired: "Veuillez accepter les conditions générales pour continuer.",
        consentError: "Impossible d'enregistrer votre acceptation. Veuillez réessayer.",
        redirecting: "Redirection vers le paiement...",
        priceTtc: "Prix total TTC",
        cleaningIncluded: "Frais de ménage inclus",
        securityDeposit: "Dépôt de garantie (demandé séparément)",
        depositToday: "À régler aujourd'hui ({{percent}} %)",
        balanceLater: "Solde prélevé {{days}} jours avant l'arrivée",
        fullPaymentToday: "Totalité à régler aujourd'hui",
        fullPaymentReason: "Arrivée dans moins de {{days}} jours"
      },
      conciergerie: {
        hero: {
          title: "Conciergerie Corse",
          subtitle: "Confiez la gestion de votre bien en Corse à une conciergerie locale, experte et engagée."
        },
        intro: "Cosy Casa Conciergerie vous propose un accompagnement sur mesure pour la gestion locative de vos biens en courte durée. Confiez l'organisation de votre location à une équipe expérimentée pour garantir à vos hôtes un séjour fluide, agréable et sans accroc.",
        intro2: "Avec notre conciergerie haut de gamme, bénéficiez d'un service de qualité combinant sérénité et performance locative optimale.",
        offers: {
          title: "Nos offres Cosy Casa conciergerie",
          evaluation: {
            title: "Évaluation de votre projet",
            desc: "Avant toute mise en location, nous réalisons une étude approfondie de votre bien en Corse. Cette phase inclut une analyse détaillée du marché local ainsi qu'un diagnostic précis des atouts de votre logement. À partir de ces éléments, nous élaborons une stratégie tarifaire sur mesure, pensée pour optimiser la rentabilité."
          },
          team: {
            title: "Une équipe dynamique et réactive",
            desc: "Cosy Casa s'appuie sur une équipe passionnée par l'hospitalité et experte en gestion locative saisonnière. À l'écoute de vos attentes, nous mettons en œuvre des solutions personnalisées avec pour objectif votre entière satisfaction."
          },
          network: {
            title: "Un réseau de partenaires",
            desc: "Cosy Casa travaille avec un réseau de prestataires locaux répartis sur toute la Corse, sélectionnés avec soin pour leur sérieux et leur expertise. Ménage, blanchisserie, maintenance : chaque service est assuré par des professionnels fiables."
          },
          quality: {
            title: "Gage de qualité",
            desc: "Avec plusieurs années d'expérience dans la conciergerie haut de gamme et la gestion de biens touristiques en Corse, Cosy Casa est devenu un acteur reconnu du secteur."
          }
        },
        advantages: {
          title: "Vos avantages avec la conciergerie Cosy Casa",
          time: {
            title: "Gain de temps et d'argent",
            desc: "Notre rémunération est directement liée aux performances de votre location. C'est pourquoi l'équipe Cosy Casa met tout en œuvre pour maximiser vos revenus locatifs, en s'appuyant sur une stratégie tarifaire dynamique et une gestion optimisée."
          },
          simple: {
            title: "Service simplifié",
            desc: "Avec Cosy Casa, vous profitez d'un service fluide et tout-en-un. Création des annonces, gestion du calendrier, communication avec les voyageurs, accueil et suivi : nous nous occupons de tout, de A à Z."
          },
          engagement: {
            title: "Engagement et responsabilité",
            desc: "Nous veillons à l'entretien irréprochable de votre bien grâce à des prestataires compétents, rigoureux et sélectionnés avec soin."
          }
        },
        cta: "Prendre rendez-vous"
      },
      proprietaires: {
        hero: {
          tagline: "CONCIERGERIE",
          title: "Conciergerie pour propriétaires",
          subtitle: "Cosy Casa gère votre bien locatif en Corse du Sud : ménage, accueil voyageurs, tarification dynamique et bien plus."
        },
        servicesTagline: "NOS SERVICES",
        servicesTitle: "Nos services",
        tarif: {
          title: "Un tarif unique et sans surprise",
          desc: "TTC de revenus générés — Frais de ménage et blanchisserie à la charge du voyageur",
          noHidden: "Pas de frais cachés",
          noCommitment: "Pas d'engagement",
          monthlyPayment: "Paiement chaque fin de mois"
        },
        espace: {
          title: "Un Espace propriétaire dédié",
          fluxiaTitle: "Gestion administrative et financière",
          fluxiaDesc: "Les flux financiers sont centralisés via un établissement spécialisé conforme à la loi Hoguet, garantissant transparence, traçabilité et reversement clair de vos loyers nets.",
          desc: "Vous bénéficiez également d'un espace propriétaire dédié, accessible sur web et mobile, comprenant :",
          feature1: "Le planning des réservations en temps réel",
          feature2: "Le suivi financier",
          feature3: "La possibilité de bloquer vos dates en toute autonomie",
          feature4: "Une messagerie directe avec notre équipe (assistance 7j/7)"
        },
        cta: "Prendre rendez-vous"
      },
      contact: {
        tagline: "CONTACT",
        title: "Nous contacter",
        subtitle: "Notre équipe est à votre disposition pour répondre à toutes vos questions.",
        writeUs: "Écrivez-nous",
        callUs: "Appelez-nous",
        mapTagline: "NOTRE SECTEUR",
        mapTitle: "Notre secteur géographique",
        info: {
          title: "Informations",
          address: "Porto-Vecchio, Corse du Sud",
          email: "hello@conciergerie-cosycasa.fr"
        }
      },
      footer: {
        tagline: "Conciergerie en Corse du Sud – Services premium pour propriétaires et vacanciers.",
        quickLinks: "Liens Rapides",
        contact: "Contact",
        legal: "Mentions Légales",
        privacy: "Politique de Confidentialité",
        cgv: "Conditions Générales de Vente",
        rights: "Tous droits réservés",
        googleMyBusiness: "Voir sur Google"
      },
      common: {
        loading: "Chargement...",
        error: "Une erreur est survenue",
        back: "Retour",
        close: "Fermer",
        save: "Enregistrer",
        cancel: "Annuler"
      }
    }
  },
  en: {
    translation: {
      nav: {
        home: "Home",
        services: "Our services",
        servicesOwner: "You are an owner",
        servicesTraveler: "You are a traveler",
        sectors: "Sectors",
        properties: "Rentals",
        conciergerie: "Concierge",
        about: "About",
        partners: "Partners",
        blog: "Blog",
        contact: "Contact",
        book: "Book"
      },
      hero: {
        tagline: "SOUTHERN CORSICA",
        title: "Your Concierge Service In Southern Corsica",
        subtitle: "Enhance. Welcome. Enchant.",
        cta: "Book an appointment"
      },
      welcome: {
        tagline: "WELCOME",
        title: "Short-Term Rental Expert",
        p1: "Cosy Casa offers you services to delegate with peace of mind and maximize your performance!",
        p2: "No more operational hassles, welcome peace of mind. Your property is in good hands, offering your travelers a smooth and worry-free experience."
      },
      owner: {
        tagline: "OWNERS",
        title: "You are an owner",
        desc: "Free yourself from the worries of managing your property with our concierge service.",
        desc2: "Our methodology and professional tools guarantee you maximum profitability and perfect peace of mind.",
        motto: "Do nothing... but do it well!",
        services: {
          s1: "Find tenants",
          s2: "Organize booking schedule",
          s3: "Welcome and serve travelers",
          s4: "Maintain your property",
          s5: "Handle unexpected events"
        },
        cta: "Details of our services"
      },
      traveler: {
        tagline: "TRAVELERS",
        title: "You are a traveler.",
        desc: "Explore the ease of booking off-platform with Cosy Casa.",
        desc2: "Our exclusive range of properties offers you a worry-free travel experience.",
        desc3: "Let yourself be welcomed as a guest and discover our recommended addresses, services, and activity ideas.",
        cta: "Discover our properties"
      },
      testimonials: {
        title: "Testimonials",
        items: [
          { text: "Excellent contact, Julie is very professional and attentive to detail. Highly recommended!", author: "Stéphane" },
          { text: "Wonderful, attentive, great advice, top-notch service.", author: "Lilou" },
          { text: "A reliable and efficient collaboration. The system is simple and the dashboard allows real-time tracking of our property's activity. Regular income, now passive thanks to Cosy Casa.", author: "Thomas" },
          { text: "We used to do everything ourselves and the rental took up a huge amount of time. Not to mention the inconveniences. Since entrusting our property to Cosy Casa, we are freed and delighted: our income has increased while doing nothing.", author: "Marie Christine" },
          { text: "We called on Julie for the summer rental of our property. Very attentive, available and reliable. I recommend!", author: "Noemi" }
        ]
      },
      blog: {
        title: "Our trends",
        lecci: {
          title: "Cosy Casa Concierge in Lecci",
          excerpt: "Cosy Casa Concierge Lecci offers you tailored support for the rental management of your short-term properties."
        },
        pinarello: {
          title: "Cosy Casa Concierge in Pinarello",
          excerpt: "Cosy Casa Concierge Pinarello offers personalized support to simplify the rental management of your properties."
        },
        corse: {
          title: "Cosy Casa Concierge in Corsica",
          excerpt: "Cosy Casa Concierge offers tailored support for the rental management of your properties throughout Corsica."
        }
      },
      search: {
        title: "Find your ideal stay",
        checkIn: "Check-in",
        checkOut: "Check-out",
        guests: "Guests",
        guest: "guest",
        guestsPlural: "guests",
        search: "Search",
        selectDate: "Select"
      },
      properties: {
        title: "Our Rentals",
        subtitle: "Properties available for rent in Southern Corsica",
        filter: "Filter by category",
        all: "All",
        from: "From",
        perNight: "/ night",
        beds: "bedrooms",
        baths: "bathrooms",
        guests: "max guests",
        viewProperty: "View property",
        contactUs: "Contact us",
        showcase: "On request"
      },
      categories: {
        title: "Our Selection",
        subtitle: "Our properties in Southern Corsica",
        bedrooms_1_2: "1-2 Bedrooms",
        bedrooms_1_2_desc: "Ideal for a couple or small family",
        bedrooms_3_4: "3-4 Bedrooms",
        bedrooms_3_4_desc: "Perfect for families and groups of friends",
        bedrooms_5plus: "5+ Bedrooms",
        bedrooms_5plus_desc: "For large family or group stays",
        vue_mer: "Sea View",
        vue_mer_desc: "Breathtaking panoramas over the Mediterranean",
        plage_a_pieds: "Beach Walking Distance",
        plage_a_pieds_desc: "Access the most beautiful beaches in just a few steps",
        pieds_dans_eau: "Waterfront",
        pieds_dans_eau_desc: "The ultimate luxury: the sea at your feet",
        capacity_2_4: "2-4 guests",
        capacity_6_8: "6-8 guests",
        capacity_10plus: "10+ guests"
      },
      property: {
        description: "Description",
        amenities: "Amenities",
        location: "Location",
        availability: "Availability",
        bookNow: "Book now",
        contactForInfo: "Contact for info",
        priceFrom: "From",
        perNight: "/ night",
        totalPrice: "Total price",
        nights: "nights",
        night: "night",
        selectDates: "Select your dates",
        guests: "Number of guests"
      },
      booking: {
        title: "Complete your booking",
        summary: "Summary",
        yourInfo: "Your information",
        firstName: "First name",
        lastName: "Last name",
        email: "Email",
        phone: "Phone",
        specialRequests: "Special requests",
        confirm: "Confirm booking",
        success: "Booking confirmed!",
        successMsg: "You will receive a confirmation email shortly.",
        acceptCgv: "I have read and accept the <cgv>Terms and Conditions of Sale</cgv> and the <cancel>cancellation policy</cancel>.",
        contractNotice: "The rental contract is concluded with GRAVITIMMO / FLUXIA, a licensed real estate agent (carte professionnelle G) mandated by the owner. Payment is collected by FLUXIA into a dedicated escrow account. Paying the deposit constitutes acceptance of the contract, the terms of sale and the inventory.",
        consentRequired: "Please accept the terms and conditions to continue.",
        consentError: "We could not record your acceptance. Please try again.",
        redirecting: "Redirecting to payment...",
        priceTtc: "Total price (taxes included)",
        cleaningIncluded: "Cleaning fee included",
        securityDeposit: "Security deposit (requested separately)",
        depositToday: "Due today ({{percent}}%)",
        balanceLater: "Balance charged {{days}} days before arrival",
        fullPaymentToday: "Full amount due today",
        fullPaymentReason: "Arrival in less than {{days}} days"
      },
      conciergerie: {
        hero: {
          title: "Corsica Concierge",
          subtitle: "Entrust the management of your property in Corsica to a local, expert and committed concierge."
        },
        intro: "Cosy Casa Concierge offers tailored support for the rental management of your short-term properties. Entrust the organization of your rental to an experienced team to guarantee your guests a smooth, pleasant and hassle-free stay.",
        intro2: "With our premium concierge service, benefit from quality service combining serenity and optimal rental performance.",
        offers: {
          title: "Our Cosy Casa concierge offers",
          evaluation: {
            title: "Project evaluation",
            desc: "Before any rental, we carry out a thorough study of your property in Corsica. This phase includes a detailed analysis of the local market and a precise diagnosis of your property's assets."
          },
          team: {
            title: "A dynamic and responsive team",
            desc: "Cosy Casa relies on a team passionate about hospitality and expert in seasonal rental management. Attentive to your expectations, we implement personalized solutions."
          },
          network: {
            title: "A network of partners",
            desc: "Cosy Casa works with a network of local service providers throughout Corsica, carefully selected for their reliability and expertise."
          },
          quality: {
            title: "Quality guarantee",
            desc: "With several years of experience in premium concierge and tourist property management in Corsica, Cosy Casa has become a recognized player in the sector."
          }
        },
        advantages: {
          title: "Your advantages with Cosy Casa concierge",
          time: {
            title: "Save time and money",
            desc: "Our compensation is directly linked to the performance of your rental. That's why the Cosy Casa team does everything to maximize your rental income."
          },
          simple: {
            title: "Simplified service",
            desc: "With Cosy Casa, you enjoy a smooth, all-in-one service. Ad creation, calendar management, traveler communication, welcome and follow-up: we take care of everything."
          },
          engagement: {
            title: "Commitment and responsibility",
            desc: "We ensure the impeccable maintenance of your property through competent, rigorous and carefully selected service providers."
          }
        },
        cta: "Book an appointment"
      },
      proprietaires: {
        hero: { tagline: "CONCIERGE", title: "Concierge for property owners", subtitle: "Cosy Casa manages your rental property in Southern Corsica: cleaning, guest welcome, dynamic pricing and more." },
        servicesTagline: "OUR SERVICES", servicesTitle: "Our services",
        tarif: { title: "A single, no-surprise rate", desc: "Including tax on generated revenue — Cleaning and laundry fees charged to the traveler", noHidden: "No hidden fees", noCommitment: "No commitment", monthlyPayment: "Monthly payment" },
        espace: { title: "A dedicated owner space", fluxiaTitle: "Administrative and financial management", fluxiaDesc: "Financial flows are centralized through a specialized institution compliant with the Hoguet law, guaranteeing transparency, traceability and clear remittance of your net rental income.", desc: "You also benefit from a dedicated owner space, accessible on web and mobile, including:", feature1: "Booking schedule in real time", feature2: "Financial monitoring", feature3: "Ability to block your dates independently", feature4: "Direct messaging with our team (7/7 support)" },
        cta: "Book an appointment"
      },
      contact: {
        tagline: "CONTACT",
        title: "Contact us",
        subtitle: "Our team is at your disposal to answer all your questions.",
        writeUs: "Write to us",
        callUs: "Call us",
        mapTagline: "OUR AREA",
        mapTitle: "Our geographic area",
        info: {
          title: "Information",
          address: "Porto-Vecchio, Southern Corsica",
          email: "hello@conciergerie-cosycasa.fr"
        }
      },
      footer: {
        tagline: "Concierge service in Southern Corsica – Premium services for owners and vacationers.",
        quickLinks: "Quick Links",
        contact: "Contact",
        legal: "Legal Notice",
        privacy: "Privacy Policy",
        cgv: "Terms and Conditions of Sale",
        rights: "All rights reserved",
        googleMyBusiness: "View on Google"
      },
      common: {
        loading: "Loading...",
        error: "An error occurred",
        back: "Back",
        close: "Close",
        save: "Save",
        cancel: "Cancel"
      }
    }
  },
  es: {
    translation: {
      nav: {
        home: "Inicio",
        services: "Nuestros servicios",
        servicesOwner: "Soy propietario",
        servicesTraveler: "Soy viajero",
        sectors: "Sectores",
        properties: "Alquileres",
        conciergerie: "Conserjería",
        about: "Acerca de",
        partners: "Socios",
        blog: "Blog",
        contact: "Contacto",
        book: "Reservar"
      },
      hero: {
        tagline: "CÓRCEGA DEL SUR",
        title: "Su Conserjería En Córcega del Sur",
        subtitle: "Valorizar. Acoger. Encantar.",
        cta: "Pedir cita"
      },
      welcome: {
        tagline: "BIENVENIDO",
        title: "Experto en Alquiler de Corta Duración",
        p1: "Cosy Casa le ofrece sus servicios para delegar con toda tranquilidad y maximizar su rendimiento.",
        p2: "Se acabaron las complicaciones operativas, bienvenida la tranquilidad. Su alojamiento está en buenas manos."
      },
      owner: {
        tagline: "PROPIETARIOS",
        title: "Es usted propietario",
        desc: "Libérese de las preocupaciones de gestión de su propiedad con nuestro servicio de conserjería.",
        desc2: "Nuestra metodología y herramientas profesionales le garantizan una rentabilidad máxima.",
        motto: "No hacer nada… ¡pero hacerlo bien!",
        services: { s1: "Encontrar inquilinos", s2: "Organizar el planning", s3: "Acoger y servir viajeros", s4: "Mantener su alojamiento", s5: "Paliar los imprevistos" },
        cta: "Detalles de nuestros servicios"
      },
      traveler: {
        tagline: "VIAJEROS",
        title: "Es usted viajero.",
        desc: "Explore la facilidad de reservar fuera de plataformas con Cosy Casa.",
        desc2: "Nuestra gama exclusiva de alojamientos le ofrece una experiencia de viaje sin preocupaciones.",
        desc3: "Déjese acoger como un invitado y descubra nuestras direcciones, servicios e ideas de actividades.",
        cta: "Descubrir nuestras propiedades"
      },
      testimonials: {
        title: "Testimonios",
        items: [
          { text: "Excelente contacto, Julie es muy profesional y atenta al detalle. ¡La recomiendo!", author: "Stéphane" },
          { text: "Magnífico, a la escucha, buen consejo, servicio a la altura.", author: "Lilou" },
          { text: "Una colaboración fiable y eficaz. Ingresos regulares gracias a Cosy Casa.", author: "Thomas" },
          { text: "Desde que confiamos nuestro alojamiento a Cosy Casa, estamos liberados y encantados.", author: "Marie Christine" },
          { text: "Recurrimos a Julie para el alquiler de verano. Muy atenta, disponible y fiable.", author: "Noemi" }
        ]
      },
      blog: {
        title: "Nuestras tendencias",
        lecci: { title: "Conserjería Cosy Casa en Lecci", excerpt: "Acompañamiento a medida para la gestión locativa en Lecci." },
        pinarello: { title: "Conserjería Cosy Casa en Pinarello", excerpt: "Acompañamiento personalizado en Pinarello." },
        corse: { title: "Conserjería Cosy Casa en Córcega", excerpt: "Acompañamiento por toda Córcega." }
      },
      search: { title: "Encuentre su estancia ideal", checkIn: "Llegada", checkOut: "Salida", guests: "Huéspedes", guest: "huésped", guestsPlural: "huéspedes", search: "Buscar", selectDate: "Seleccionar" },
      properties: { title: "Nuestros Alquileres", subtitle: "Alojamientos disponibles en Córcega del Sur", filter: "Filtrar", all: "Todos", from: "Desde", perNight: "/ noche", beds: "habitaciones", baths: "baños", guests: "huéspedes máx", viewProperty: "Ver propiedad", contactUs: "Contáctenos", showcase: "Bajo petición" },
      categories: { title: "Nuestra Selección", subtitle: "Nuestros alojamientos", bedrooms_1_2: "1-2 Habitaciones", bedrooms_1_2_desc: "Ideal para una pareja o familia pequeña", bedrooms_3_4: "3-4 Habitaciones", bedrooms_3_4_desc: "Perfecto para familias y grupos", bedrooms_5plus: "5+ Habitaciones", bedrooms_5plus_desc: "Para grandes estancias familiares o entre amigos", vue_mer: "Vista al Mar", vue_mer_desc: "Panoramas sobre el Mediterráneo", plage_a_pieds: "Playa a Pie", plage_a_pieds_desc: "Las playas más bellas a pocos pasos", pieds_dans_eau: "Frente al Mar", pieds_dans_eau_desc: "El lujo supremo", capacity_2_4: "2-4 personas", capacity_6_8: "6-8 personas", capacity_10plus: "+10 pers" },
      property: { description: "Descripción", amenities: "Equipamientos", location: "Ubicación", availability: "Disponibilidad", bookNow: "Reservar ahora", contactForInfo: "Contactar", priceFrom: "Desde", perNight: "/ noche", totalPrice: "Precio total", nights: "noches", night: "noche", selectDates: "Seleccione sus fechas", guests: "Número de huéspedes" },
      booking: { title: "Finalizar reserva", summary: "Resumen", yourInfo: "Su información", firstName: "Nombre", lastName: "Apellido", email: "Email", phone: "Teléfono", specialRequests: "Peticiones especiales", confirm: "Confirmar reserva", success: "¡Reserva confirmada!", successMsg: "Recibirá un email de confirmación.",
        acceptCgv: "He leído y acepto las <cgv>Condiciones Generales de Venta</cgv> y las <cancel>condiciones de cancelación</cancel>.",
        contractNotice: "El contrato de alquiler se celebra con GRAVITIMMO / FLUXIA, agente inmobiliario titular de la tarjeta profesional G, mandatado por el propietario. El pago lo cobra FLUXIA en una cuenta de depósito en garantía. El pago del anticipo implica la aceptación del contrato, de las condiciones generales y del inventario.",
        consentRequired: "Acepte las condiciones generales para continuar.",
        consentError: "No se pudo registrar su aceptación. Inténtelo de nuevo.",
        redirecting: "Redirigiendo al pago...",
        priceTtc: "Precio total (impuestos incluidos)",
        cleaningIncluded: "Gastos de limpieza incluidos",
        securityDeposit: "Fianza (solicitada por separado)",
        depositToday: "A pagar hoy ({{percent}} %)",
        balanceLater: "Saldo cobrado {{days}} días antes de la llegada",
        fullPaymentToday: "Importe total a pagar hoy",
        fullPaymentReason: "Llegada en menos de {{days}} días" },
      conciergerie: {
        hero: { title: "Conserjería Córcega", subtitle: "Confíe la gestión de su propiedad a una conserjería local, experta y comprometida." },
        intro: "Cosy Casa le ofrece un acompañamiento a medida para la gestión locativa de sus bienes.",
        intro2: "Con nuestra conserjería premium, benefíciese de un servicio de calidad.",
        offers: { title: "Nuestras ofertas", evaluation: { title: "Evaluación del proyecto", desc: "Estudio completo de su propiedad y el mercado local." }, team: { title: "Equipo dinámico y reactivo", desc: "Equipo apasionado y experto en gestión locativa." }, network: { title: "Red de socios", desc: "Red de proveedores locales seleccionados." }, quality: { title: "Garantía de calidad", desc: "Años de experiencia en conserjería premium." } },
        advantages: { title: "Sus ventajas con Cosy Casa", time: { title: "Ahorre tiempo y dinero", desc: "Maximizamos sus ingresos con tarifas dinámicas." }, simple: { title: "Servicio simplificado", desc: "Gestión completa de A a Z." }, engagement: { title: "Compromiso y responsabilidad", desc: "Mantenimiento impecable de su propiedad." } },
        cta: "Pedir cita"
      },
      proprietaires: {
        hero: { tagline: "CONSERJERÍA", title: "Conserjería para propietarios", subtitle: "Cosy Casa gestiona su propiedad en Córcega del Sur." },
        servicesTagline: "NUESTROS SERVICIOS", servicesTitle: "Nuestros servicios",
        tarif: { title: "Una tarifa única y sin sorpresas", desc: "IVA incluido sobre los ingresos — Gastos de limpieza a cargo del viajero", noHidden: "Sin gastos ocultos", noCommitment: "Sin compromiso", monthlyPayment: "Pago mensual" },
        espace: { title: "Un espacio propietario dedicado", fluxiaTitle: "Gestión administrativa y financiera", fluxiaDesc: "Los flujos financieros se centralizan a través de un establecimiento especializado conforme a la ley Hoguet, garantizando transparencia, trazabilidad y una devolución clara de sus alquileres netos.", desc: "También dispone de un espacio propietario dedicado, accesible en web y móvil, que incluye:", feature1: "El planning de reservas en tiempo real", feature2: "El seguimiento financiero", feature3: "La posibilidad de bloquear sus fechas de forma autónoma", feature4: "Mensajería directa con nuestro equipo (asistencia 7/7)" },
        cta: "Pedir cita"
      },
      contact: { tagline: "CONTACTO", title: "Contáctenos", subtitle: "Nuestro equipo está a su disposición.", writeUs: "Escríbanos", callUs: "Llámenos", mapTagline: "NUESTRO SECTOR", mapTitle: "Nuestro sector geográfico", info: { title: "Información", address: "Porto-Vecchio, Córcega del Sur", email: "hello@conciergerie-cosycasa.fr" } },
      footer: { tagline: "Conserjería en Córcega del Sur – Servicios premium.", quickLinks: "Enlaces", contact: "Contacto", legal: "Aviso Legal", privacy: "Privacidad", cgv: "Condiciones Generales de Venta", rights: "Todos los derechos reservados" },
      common: { loading: "Cargando...", error: "Error", back: "Volver", close: "Cerrar", save: "Guardar", cancel: "Cancelar" }
    }
  },
  it: {
    translation: {
      nav: {
        home: "Home",
        services: "I nostri servizi",
        servicesOwner: "Sei proprietario",
        servicesTraveler: "Sei viaggiatore",
        sectors: "Settori",
        properties: "Affitti",
        conciergerie: "Concierge",
        about: "Chi siamo",
        partners: "Partner",
        blog: "Blog",
        contact: "Contatto",
        book: "Prenota"
      },
      hero: {
        tagline: "CORSICA DEL SUD",
        title: "Il Vostro Concierge In Corsica del Sud",
        subtitle: "Valorizzare. Accogliere. Incantare.",
        cta: "Prenota un appuntamento"
      },
      welcome: {
        tagline: "BENVENUTI",
        title: "Esperti in Affitti Brevi",
        p1: "Cosy Casa vi offre i suoi servizi per delegare in tutta serenità e massimizzare le prestazioni!",
        p2: "Basta problemi operativi, benvenuta la tranquillità. Il vostro alloggio è in buone mani."
      },
      owner: {
        tagline: "PROPRIETARI",
        title: "Sei un proprietario",
        desc: "Liberatevi dalle preoccupazioni di gestione con il nostro servizio di concierge.",
        desc2: "La nostra metodologia garantisce massima redditività e tranquillità.",
        motto: "Non fare nulla… ma farlo bene!",
        services: { s1: "Trovare inquilini", s2: "Organizzare il planning", s3: "Accogliere i viaggiatori", s4: "Mantenere l'alloggio", s5: "Gestire gli imprevisti" },
        cta: "Dettagli dei nostri servizi"
      },
      traveler: {
        tagline: "VIAGGIATORI",
        title: "Sei un viaggiatore.",
        desc: "Esplora la facilità di prenotare fuori dalle piattaforme con Cosy Casa.",
        desc2: "La nostra gamma esclusiva di alloggi offre un'esperienza senza pensieri.",
        desc3: "Lasciatevi accogliere come ospiti e scoprite i nostri indirizzi, servizi e idee di attività.",
        cta: "Scopri le nostre proprietà"
      },
      testimonials: {
        title: "Testimonianze",
        items: [
          { text: "Ottimo contatto, Julie è molto professionale e attenta ai dettagli. Da consigliare!", author: "Stéphane" },
          { text: "Magnifico, all'ascolto, buoni consigli, servizio all'altezza.", author: "Lilou" },
          { text: "Collaborazione affidabile ed efficace. Reddito regolare grazie a Cosy Casa.", author: "Thomas" },
          { text: "Da quando abbiamo affidato il nostro alloggio a Cosy Casa, siamo liberi e soddisfatti.", author: "Marie Christine" },
          { text: "Ci siamo rivolti a Julie per l'affitto estivo. Molto attenta e affidabile.", author: "Noemi" }
        ]
      },
      blog: {
        title: "Le nostre tendenze",
        lecci: { title: "Concierge Cosy Casa a Lecci", excerpt: "Accompagnamento su misura per la gestione locativa a Lecci." },
        pinarello: { title: "Concierge Cosy Casa a Pinarello", excerpt: "Accompagnamento personalizzato a Pinarello." },
        corse: { title: "Concierge Cosy Casa in Corsica", excerpt: "Accompagnamento su misura in tutta la Corsica." }
      },
      search: { title: "Trova il tuo soggiorno ideale", checkIn: "Check-in", checkOut: "Check-out", guests: "Ospiti", guest: "ospite", guestsPlural: "ospiti", search: "Cerca", selectDate: "Seleziona" },
      properties: { title: "I Nostri Affitti", subtitle: "Alloggi disponibili in Corsica del Sud", filter: "Filtra", all: "Tutti", from: "Da", perNight: "/ notte", beds: "camere", baths: "bagni", guests: "ospiti max", viewProperty: "Vedi proprietà", contactUs: "Contattaci", showcase: "Su richiesta" },
      categories: { title: "La Nostra Selezione", subtitle: "I nostri alloggi", bedrooms_1_2: "1-2 Camere", bedrooms_1_2_desc: "Ideale per una coppia o piccola famiglia", bedrooms_3_4: "3-4 Camere", bedrooms_3_4_desc: "Perfetto per famiglie e gruppi", bedrooms_5plus: "5+ Camere", bedrooms_5plus_desc: "Per grandi soggiorni in famiglia o tra amici", vue_mer: "Vista Mare", vue_mer_desc: "Panorami sul Mediterraneo", plage_a_pieds: "Spiaggia a Piedi", plage_a_pieds_desc: "Le spiagge più belle a pochi passi", pieds_dans_eau: "Sul Mare", pieds_dans_eau_desc: "Il lusso supremo", capacity_2_4: "2-4 persone", capacity_6_8: "6-8 persone", capacity_10plus: "+10 pers" },
      property: { description: "Descrizione", amenities: "Dotazioni", location: "Posizione", availability: "Disponibilità", bookNow: "Prenota ora", contactForInfo: "Contatta", priceFrom: "Da", perNight: "/ notte", totalPrice: "Prezzo totale", nights: "notti", night: "notte", selectDates: "Seleziona le date", guests: "Numero di ospiti" },
      booking: { title: "Completa la prenotazione", summary: "Riepilogo", yourInfo: "I tuoi dati", firstName: "Nome", lastName: "Cognome", email: "Email", phone: "Telefono", specialRequests: "Richieste speciali", confirm: "Conferma", success: "Prenotazione confermata!", successMsg: "Riceverai un'email a breve.",
        acceptCgv: "Ho letto e accetto le <cgv>Condizioni Generali di Vendita</cgv> e le <cancel>condizioni di cancellazione</cancel>.",
        contractNotice: "Il contratto di locazione è concluso con GRAVITIMMO / FLUXIA, agente immobiliare titolare della carta professionale G, incaricato dal proprietario. Il pagamento è incassato da FLUXIA su un conto vincolato dedicato. Il pagamento dell'acconto vale accettazione del contratto, delle condizioni generali e dell'inventario.",
        consentRequired: "Accetta le condizioni generali per continuare.",
        consentError: "Impossibile registrare la tua accettazione. Riprova.",
        redirecting: "Reindirizzamento al pagamento...",
        priceTtc: "Prezzo totale (tasse incluse)",
        cleaningIncluded: "Spese di pulizia incluse",
        securityDeposit: "Deposito cauzionale (richiesto separatamente)",
        depositToday: "Da pagare oggi ({{percent}} %)",
        balanceLater: "Saldo addebitato {{days}} giorni prima dell'arrivo",
        fullPaymentToday: "Importo totale da pagare oggi",
        fullPaymentReason: "Arrivo tra meno di {{days}} giorni" },
      conciergerie: {
        hero: { title: "Concierge Corsica", subtitle: "Affidate la gestione della vostra proprietà a un concierge locale, esperto e impegnato." },
        intro: "Cosy Casa offre un accompagnamento su misura per la gestione locativa dei vostri beni.",
        intro2: "Con il nostro concierge premium, qualità e serenità garantite.",
        offers: { title: "Le nostre offerte", evaluation: { title: "Valutazione del progetto", desc: "Studio approfondito della proprietà e del mercato." }, team: { title: "Team dinamico e reattivo", desc: "Team appassionato e esperto in gestione locativa." }, network: { title: "Rete di partner", desc: "Fornitori locali selezionati con cura." }, quality: { title: "Garanzia di qualità", desc: "Anni di esperienza nel concierge premium." } },
        advantages: { title: "I vostri vantaggi con Cosy Casa", time: { title: "Risparmio di tempo e denaro", desc: "Massimizziamo i vostri ricavi con tariffe dinamiche." }, simple: { title: "Servizio semplificato", desc: "Gestione completa dalla A alla Z." }, engagement: { title: "Impegno e responsabilità", desc: "Manutenzione impeccabile della proprietà." } },
        cta: "Prenota un appuntamento"
      },
      proprietaires: {
        hero: { tagline: "CONCIERGE", title: "Concierge per proprietari", subtitle: "Cosy Casa gestisce la vostra proprietà in Corsica del Sud." },
        servicesTagline: "I NOSTRI SERVIZI", servicesTitle: "I nostri servizi",
        tarif: { title: "Una tariffa unica e senza sorprese", desc: "IVA inclusa sui ricavi — Pulizia a carico del viaggiatore", noHidden: "Nessun costo nascosto", noCommitment: "Nessun impegno", monthlyPayment: "Pagamento mensile" },
        espace: { title: "Uno spazio proprietario dedicato", fluxiaTitle: "Gestione amministrativa e finanziaria", fluxiaDesc: "I flussi finanziari sono centralizzati tramite un istituto specializzato conforme alla legge Hoguet, garantendo trasparenza, tracciabilità e una chiara restituzione dei vostri affitti netti.", desc: "Beneficiate inoltre di uno spazio proprietario dedicato, accessibile su web e mobile, che comprende:", feature1: "Il planning delle prenotazioni in tempo reale", feature2: "Il monitoraggio finanziario", feature3: "La possibilità di bloccare le date in autonomia", feature4: "Messaggistica diretta con il nostro team (assistenza 7/7)" },
        cta: "Prenota un appuntamento"
      },
      contact: { tagline: "CONTATTO", title: "Contattaci", subtitle: "Il nostro team è a vostra disposizione.", writeUs: "Scrivici", callUs: "Chiamaci", mapTagline: "IL NOSTRO SETTORE", mapTitle: "Il nostro settore geografico", info: { title: "Informazioni", address: "Porto-Vecchio, Corsica del Sud", email: "hello@conciergerie-cosycasa.fr" } },
      footer: { tagline: "Concierge in Corsica del Sud – Servizi premium.", quickLinks: "Link Rapidi", contact: "Contatto", legal: "Note Legali", privacy: "Privacy", cgv: "Condizioni Generali di Vendita", rights: "Tutti i diritti riservati" },
      common: { loading: "Caricamento...", error: "Errore", back: "Indietro", close: "Chiudi", save: "Salva", cancel: "Annulla" }
    }
  }
};

// Initialisation SYNCHRONE en francais (initImmediate: false) pour que le site
// soit rendu cote serveur : avant, le provider attendait l'evenement
// 'initialized' (asynchrone) et renvoyait null, donc tout le HTML etait vide
// jusqu'a l'hydratation (LCP/FCP catastrophiques, voir audit Lighthouse).
// La detection de langue (querystring/localStorage/navigateur) est faite
// apres montage dans app/_providers/I18nProvider.tsx, cote client uniquement,
// pour eviter tout decalage d'hydratation serveur/client.
i18n
  .use(initReactI18next)
  .init({
    resources,
    lng: 'fr',
    fallbackLng: 'fr',
    initImmediate: false,
    react: { useSuspense: false },
    debug: false,
    interpolation: {
      escapeValue: false
    },
  });

export default i18n;
