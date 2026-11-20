import type { Metadata } from 'next';
import Link from 'next/link';

export const metadata: Metadata = {
  title: 'Conditions Générales de Vente – Cosy Casa',
  description:
    'Conditions générales de vente et conditions d\'annulation des réservations en ligne directes de Cosy Casa Conciergerie, Corse du Sud.',
};

// Conditions Générales de Vente — texte contractuel en français uniquement,
// comme les autres pages légales. Source : modèle de contrat de réservation
// directe et CGV fournis par GRAVITIMMO / FLUXIA. Toute modification de ce
// texte doit s'accompagner d'un changement de CGV_VERSION côté backend.
export default function CgvPage() {
  return (
    <div className="pt-40 md:pt-44 pb-20">
      <div className="orso-container">
        <div className="max-w-3xl mx-auto">
          <h1 className="orso-h1 mb-4">Conditions Générales de Vente</h1>
          <p className="orso-caption mb-12 text-gray-500">
            Réservation en ligne directe — Location de vacances
          </p>

          <div className="prose prose-gray max-w-none space-y-8">
            <section>
              <h2 className="orso-h3 mb-4">Préambule</h2>
              <p className="orso-body">
                Les présentes Conditions Générales de Vente (CGV) régissent les relations contractuelles entre :
              </p>
              <ul className="list-disc pl-6 orso-body space-y-2 mt-4">
                <li>
                  La société <strong>SARL AT OME</strong>, exploitant la marque COSY CASA, prestataire de services de conciergerie (ci-après « la Conciergerie ») ;
                </li>
                <li>
                  La société <strong>GRAVITIMMO</strong>, SARL immatriculée au RCS de Paris sous le numéro 984 748 889, dont le siège social est situé 26 rue Bosquet, 75007 Paris, titulaire de la carte professionnelle G au sens de la loi n° 70-9 du 2 janvier 1970 dite loi Hoguet, exploitant la marque commerciale <strong>FLUXIA</strong> (ci-après « FLUXIA ») ;
                </li>
                <li>
                  Toute personne procédant à une réservation d&apos;un bien immobilier proposé à la location de courte durée (ci-après « le Voyageur »).
                </li>
              </ul>
              <p className="orso-body mt-4">
                La société AT OME agit exclusivement en qualité de prestataire de services de conciergerie pour le compte de propriétaires. Elle n&apos;est ni propriétaire des biens proposés à la location, ni agent immobilier, et ne détient pas de carte professionnelle au sens de la loi Hoguet.
              </p>
              <p className="orso-body mt-4">
                FLUXIA agit en qualité d&apos;agent immobilier mandaté par les propriétaires des biens proposés à la location. À ce titre, FLUXIA conclut directement le contrat de location avec le Voyageur, assure l&apos;encaissement des fonds et leur reversement via un compte séquestre dédié, et délègue les prestations matérielles liées au séjour (accueil, remise des clés, assistance, ménage, maintenance, etc.) à la Conciergerie.
              </p>
              <p className="orso-body mt-4">
                L&apos;acceptation des présentes CGV emporte également acceptation pleine et entière des Conditions Générales de Vente de GRAVITIMMO / FLUXIA, communiquées préalablement à la validation de la réservation.
              </p>
            </section>

            <section>
              <h2 className="orso-h3 mb-4">Article 1 – Objet</h2>
              <p className="orso-body">
                Les présentes CGV ont pour objet de définir les conditions de réservation des biens proposés sur le site <strong>conciergerie-cosycasa.fr</strong>, les modalités de paiement, ainsi que les droits et obligations des parties.
              </p>
            </section>

            <section>
              <h2 className="orso-h3 mb-4">Article 2 – Formation du contrat</h2>
              <p className="orso-body">
                Le contrat de location est conclu directement entre le Voyageur et FLUXIA, agissant en qualité d&apos;agent immobilier titulaire de la carte professionnelle G, en vertu d&apos;un mandat confié par le propriétaire du bien. Dans le cadre de ce mandat, FLUXIA assure la commercialisation du bien, la conclusion du contrat ainsi que l&apos;encaissement et le reversement des loyers.
              </p>
              <p className="orso-body mt-4">
                Un contrat de réservation directe reprenant la référence de la réservation, l&apos;identité du Voyageur, la désignation du bien, le prix, l&apos;échéancier de paiement et les conditions d&apos;annulation est adressé au Voyageur par courrier électronique. Il est établi en un exemplaire électronique unique et conservé par FLUXIA pendant la durée légale.
              </p>
            </section>

            <section>
              <h2 className="orso-h3 mb-4">Article 3 – Réservation</h2>
              <p className="orso-body">
                Le Voyageur sélectionne un bien et procède à sa réservation en ligne. Toute réservation devient ferme et définitive après validation du paiement de l&apos;acompte et acceptation des présentes CGV.
              </p>
              <p className="orso-body mt-4">
                FLUXIA se réserve le droit de refuser ou d&apos;annuler toute réservation en cas de fraude, ou de non-acceptation des présentes conditions et des CGV de GRAVITIMMO annexées à celles-ci.
              </p>
            </section>

            <section>
              <h2 className="orso-h3 mb-4">Article 4 – Prix</h2>
              <p className="orso-body">
                Les prix sont indiqués en euros, toutes taxes comprises. Ils comprennent le prix de la location fixé par le propriétaire, les frais de service éventuels, le ménage, et toute prestation complémentaire indiquée lors de la réservation. Le détail du prix (nuitées, frais de ménage, frais de linge, taxe de séjour et prestations annexes) figure sur la facture jointe au contrat de réservation.
              </p>
            </section>

            <section id="paiement">
              <h2 className="orso-h3 mb-4">Article 5 – Modalités de paiement</h2>
              <p className="orso-body">
                Le paiement est réalisé en ligne via la solution sécurisée Stripe. Les fonds sont encaissés par la société FLUXIA sur un compte séquestre dédié, puis reversés conformément aux engagements contractuels à la Conciergerie et au propriétaire.
              </p>
              <p className="orso-body mt-4">
                La société AT OME n&apos;encaisse aucun fonds pour le compte des voyageurs et n&apos;est pas responsable des missions d&apos;encaissement et de reversement des fonds.
              </p>
              <p className="orso-body mt-4">
                Le prix du séjour est réglé en deux temps : un <strong>acompte de 20 % du montant total</strong> au moment de la réservation, puis le solde, prélevé par prélèvement bancaire <strong>30 jours avant la date d&apos;arrivée</strong> sur le moyen de paiement enregistré lors de la réservation. En procédant à sa réservation, le Voyageur autorise expressément ce prélèvement.
              </p>
              <p className="orso-body mt-4">
                Lorsque le séjour débute moins de 30 jours après la réservation, la totalité du prix est exigible au moment de la réservation.
              </p>
              <p className="orso-body mt-4">
                À défaut de paiement intégral du prix avant la date d&apos;arrivée, notamment en cas de rejet ou d&apos;échec du prélèvement du solde, FLUXIA se réserve le droit d&apos;annuler la réservation. L&apos;acompte versé reste alors acquis à FLUXIA à titre de frais d&apos;annulation.
              </p>
            </section>

            <section>
              <h2 className="orso-h3 mb-4">Article 6 – Dépôt de garantie</h2>
              <p className="orso-body">
                Un dépôt de garantie peut être exigé par le propriétaire. Son montant est indiqué sur la page du bien et dans le contrat de réservation. Il est soit préautorisé, soit encaissé via le prestataire de paiement, et restitué dans les sept jours suivant la fin du séjour, déduction faite des éventuels dommages constatés et des frais supplémentaires.
              </p>
            </section>

            <section id="annulation">
              <h2 className="orso-h3 mb-4">Article 7 – Annulation</h2>
              <p className="orso-body">
                Sauf conditions particulières précisées lors de la réservation, les conditions d&apos;annulation suivantes s&apos;appliquent :
              </p>
              <ul className="list-disc pl-6 orso-body space-y-2 mt-4">
                <li><strong>Annulation plus de 60 jours avant l&apos;arrivée :</strong> remboursement de 70 % du montant.</li>
                <li><strong>Annulation entre 60 et 30 jours avant l&apos;arrivée :</strong> remboursement de 50 % du montant.</li>
                <li><strong>Annulation moins de 30 jours avant l&apos;arrivée :</strong> montant non remboursable.</li>
                <li>En cas de départ anticipé ou de non-présentation, le montant total reste dû.</li>
                <li><strong>Défaut de paiement du solde :</strong> la réservation peut être annulée par FLUXIA ; l&apos;acompte versé reste acquis à titre de frais d&apos;annulation.</li>
              </ul>
              <p className="orso-body mt-4">
                Tout séjour commencé est dû intégralement. Les remboursements sont effectués via le prestataire de paiement.
              </p>
            </section>

            <section>
              <h2 className="orso-h3 mb-4">Article 8 – Séjour</h2>
              <p className="orso-body">
                Le Voyageur s&apos;engage à utiliser le bien paisiblement, à respecter le règlement intérieur, à ne pas dépasser la capacité d&apos;accueil et à respecter le voisinage. Les fêtes, soirées et nuisances sont strictement interdites. Toute violation pourra entraîner la résiliation immédiate du séjour sans remboursement.
              </p>
              <p className="orso-body mt-4">
                Un inventaire du mobilier et des équipements est annexé au contrat de réservation. Toute réserve sur cet inventaire doit être signalée à la Conciergerie dans les 24 heures suivant l&apos;arrivée ; à défaut, l&apos;inventaire est réputé conforme. Toute dégradation sera facturée selon l&apos;état des lieux.
              </p>
            </section>

            <section>
              <h2 className="orso-h3 mb-4">Article 9 – Responsabilité</h2>
              <p className="orso-body">
                <strong>Responsabilité de la Conciergerie.</strong> La Conciergerie est seule responsable des prestations de conciergerie, de la gestion opérationnelle du séjour et de l&apos;assistance au Voyageur. En cas de problème survenant pendant le séjour (incident, dysfonctionnement, difficulté d&apos;accès, etc.), la Conciergerie est seule chargée d&apos;intervenir.
              </p>
              <p className="orso-body mt-4">
                <strong>Responsabilité du propriétaire.</strong> Le propriétaire est seul responsable de la conformité du logement et des obligations légales de sécurité et de décence du bien.
              </p>
              <p className="orso-body mt-4">
                <strong>Responsabilité de FLUXIA.</strong> FLUXIA intervient exclusivement en qualité d&apos;agent immobilier mandaté par le propriétaire. Sa responsabilité est limitée à la conclusion du contrat de location et à la gestion des flux financiers. Elle ne saurait être tenue responsable des prestations matérielles liées au séjour, ni des manquements imputables à la Conciergerie.
              </p>
            </section>

            <section>
              <h2 className="orso-h3 mb-4">Article 10 – Données personnelles</h2>
              <p className="orso-body">
                Les données nécessaires à l&apos;exécution de la réservation et des prestations de conciergerie peuvent être transmises au propriétaire, à FLUXIA, au prestataire de paiement et, si nécessaire, aux autorités. Conformément au Règlement Général sur la Protection des Données, le Voyageur dispose sur ses données d&apos;un droit d&apos;accès, de rectification et de suppression, qu&apos;il peut exercer auprès de la Conciergerie à l&apos;adresse{' '}
                <a href="mailto:hello@conciergerie-cosycasa.fr" className="text-[#2e2e2e] underline">hello@conciergerie-cosycasa.fr</a>.
              </p>
              <p className="orso-body mt-4">
                Chacune des parties s&apos;engage à ne pas divulguer les informations confidentielles reçues de l&apos;autre partie, sauf lorsque ces informations appartiennent au domaine public, sont connues autrement qu&apos;à la suite d&apos;une violation du présent article, ou doivent être communiquées en vertu d&apos;une obligation légale ou à la demande d&apos;une autorité habilitée.
              </p>
              <p className="orso-body mt-4">
                Pour plus d&apos;informations, consultez notre{' '}
                <Link href="/privacy" className="text-[#2e2e2e] underline">Politique de Confidentialité</Link>.
              </p>
            </section>

            <section>
              <h2 className="orso-h3 mb-4">Article 11 – Force majeure</h2>
              <p className="orso-body">
                Conformément à l&apos;article 1218 du Code civil, aucune partie ne pourra être tenue responsable en cas de force majeure.
              </p>
            </section>

            <section>
              <h2 className="orso-h3 mb-4">Article 12 – Loi applicable – Litiges</h2>
              <p className="orso-body">
                Les présentes Conditions Générales sont soumises au droit français. Tout litige sera soumis aux juridictions compétentes du lieu de situation de l&apos;immeuble ou du siège de la Conciergerie.
              </p>
            </section>

            <section>
              <h2 className="orso-h3 mb-4">Article 13 – Acceptation</h2>
              <p className="orso-body">
                Le Voyageur reconnaît avoir pris connaissance des présentes CGV et les accepter sans réserve. Le contrat est conclu par voie électronique et ne requiert aucune signature.
              </p>
              <p className="orso-body mt-4">
                <strong>Le paiement de l&apos;acompte au moment de la réservation vaut acceptation des présentes CGV, du contrat de réservation directe et de l&apos;inventaire annexé.</strong> Conformément aux articles 1366 et 1367 du Code civil, la preuve de cette acceptation résulte de l&apos;enregistrement électronique du paiement conservé par FLUXIA et son prestataire de paiement, ainsi que de l&apos;enregistrement horodaté de l&apos;acceptation des CGV conservé par la Conciergerie.
              </p>
            </section>

            <p className="orso-caption mt-12 text-gray-500">
              Version du 13 septembre 2026
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
