// Every source behind the site, shown at /about/methodology/#source-list. Add new ones here when a page uses them:
// tools/check_site.py fails if a page links to a site that isn't listed.
// Names follow the site's wording rules, so official sources are described by what they hold.
type Source = [name: string, url: string];
export interface SourceGroup { title: string; note: string; items: Source[] }

export const SOURCES: SourceGroup[] = [
  { title: "Official records", note: "These are the only outside sources used for the reliability scores. The scores use inspections and recalls.", items: [
    ["Anonymised roadworthiness inspections, 2005 to 2025", "https://www.data.gov.uk/dataset/e3939ef8-30c7-4ca8-9c7c-ad9475cc9b2f/anonymised-mot-tests-and-results"],
    ["Vehicle register: motorcycles by model, year and status", "https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-files"],
    ["Official recall checker and recall file", "https://www.check-vehicle-recalls.service.gov.uk/"],
    ["Safety regulator's recalls, owner complaints and investigations", "https://www.nhtsa.gov/nhtsa-datasets-and-apis"],
    ["Official VIN decoder (used to match complaints to models)", "https://vpic.nhtsa.dot.gov/api/"],
    ["Transport Canada: Vehicle Recalls Database", "https://open.canada.ca/data/en/dataset/1ec92326-47ef-4110-b7ca-959fab03f96d"],
    ["Japan's transport ministry (MLIT): vehicle recalls", "https://www.mlit.go.jp/en/jidosha/vehicle_recall.html"],
    ["EU Safety Gate: product safety alerts", "https://ec.europa.eu/safety-gate-alerts/screen/webReport"],
  ] },
  { title: "Owners", note: "The repair log also includes entries sent through this site. Most came from these Reddit threads, and the owner quotes link to the original comments.", items: [
    ["This site's repair log", "/log/"],
    ["r/motorcycles", "https://www.reddit.com/r/motorcycles/comments/1y0bo6j/"],
    ["r/Harley", "https://www.reddit.com/r/Harley/comments/1y0bp4i/"],
    ["r/MT07", "https://www.reddit.com/r/MT07/comments/1xylfvo/"],
    ["r/MT09", "https://www.reddit.com/r/MT09/comments/1xylgb9/"],
    ["r/sgmotorbikers", "https://www.reddit.com/r/sgmotorbikers/comments/1y3igow/"],
    ["r/motorcycle", "https://www.reddit.com/r/motorcycle/comments/1y0bpfl/"],
    ["r/AussieRiders", "https://www.reddit.com/r/AussieRiders/comments/1y3if6o/"],
  ] },
  { title: "Symptoms and repair advice", note: "For parts of the clutch and fuel pump guides, I used a summary of the page. Advice marked \"General advice\" in the symptom tables doesn't come from these guides.", items: [
    ["Haynes: motorcycle clutch problems", "https://us.haynes.com/blogs/tips-tutorials/top-6-motorcycle-clutch-problems-that-affect-riding-performance"],
    ["Haynes: signs of fuel pump failure", "https://us.haynes.com/blogs/tips-tutorials/8-symptoms-of-motorcycle-fuel-pump-failure-that-occur-before-a-breakdown"],
    ["Haynes: motorcycle safety checks", "https://uk.haynes.com/blogs/tips-tutorials/motorcycle-safety-checks-to-make-before-riding"],
    ["ElectroSport: how a charging system works", "https://www.electrosport.com/pages/technical-resources-how-motorcycle-charging-system-works"],
    ["Rick's Motorsport Electrics: testing a rectifier", "https://ricksmotorsportelectrics.com/blog/how-to-test-a-motorcycle-rectifier"],
    ["Rick's Motorsport Electrics: stators", "https://ricksmotorsportelectrics.com/blog/stators-a-complete-guide"],
  ] },
  { title: "Workshop price lists", note: "Checked in November 2026. Prices may have changed since then.", items: [
    ["Iron Custom Motors", "https://ironcustommotors.com/pricing/"],
    ["John Parker Motorcycles", "https://www.johnparkermotorcycles.co.uk/motorcycle-workshop-price-list"],
    ["Lloyd's Motorcycle Performance Center", "https://lloydsmotorcycle.com/service-pricing/"],
    ["Main Street Cycle", "https://www.mainstreetcycle.com/learn-more-atvs-utvs-motorcycles-dealership--labor-rates"],
    ["Motorcycle World", "https://motorcycle-world.co.uk/fixed-priced-servicing"],
    ["Race HQ", "https://racehq.co.uk/servicing/"],
    ["Two Tyres", "https://twotyres.co.uk/?p=10658"],
  ] },
  { title: "Cost estimates", note: "These are estimates or prices reported by owners, not workshop price lists. YouMotorcycle's labour estimate was only background reading and isn't quoted on the site.", items: [
    ["MotoVault: yearly maintenance costs", "https://motovault.app/blog/motorcycle-maintenance-cost-per-year"],
    ["SlashGear: Harley-Davidson clutch replacement", "https://www.slashgear.com/2052265/harley-davidson-full-clutch-replacement-cost"],
    ["YouMotorcycle: fuel pump replacement", "https://youmotorcycle.com/how-to-tell-if-your-motorcycles-fuel-pump-is-going-bad"],
  ] },
  { title: "Consumer Reports' 2015 survey", note: "I couldn't open the original, so its figures come from these articles. Yahoo and Motorcycle.com give the same failure rates, and webBikeWorld has the repair costs.", items: [
    ["Yahoo: who makes the most reliable motorcycle?", "https://www.yahoo.com/news/makes-most-reliable-motorcycle-100025261.html"],
    ["Motorcycle.com: the most reliable motorcycle companies", "https://www.motorcycle.com/top10/the-10-most-reliable-motorcycle-companies.html"],
    ["webBikeWorld: what are the most reliable motorcycles?", "https://www.webbikeworld.com/what-are-most-reliable-motorcycles/"],
  ] },
  { title: "Lifespan research", note: "Used for comparison only. This study uses older register data and a different method, and puts motorcycle life expectancy at 7.3 years. My lifespans come from the inspections.", items: [
    ["Mercure and others: study of passenger road transport", "https://arxiv.org/abs/1702.04133"],
  ] },
  { title: "Model names and brands", note: "Used to match model names or research recalls. The brand pages' hidden search data also links to each brand's Wikipedia and Wikidata page, where there is one. I only saw the two Montesa pages in search results.", items: [
    ["Cycle News: Yamaha's FZ bikes become MT", "https://cyclenews.com/2017/11/article/yamaha-changes-fz-label-mt"],
    ["Wikipedia: Yamaha MT-09", "https://en.wikipedia.org/wiki/Yamaha_MT-09"],
    ["RideApart: Yamaha MT-09 and Tracer 9 recall", "https://www.rideapart.com/news/573006/yamaha-mt09-tracer9-ecu-recall/"],
    ["Trial Magazine: 50 years of the Montesa Cota", "https://www.pressreader.com/uk/trial-magazine/20180601/282041917794590"],
    ["Cycle Chaos: Montesa Cota 315 R", "https://www.cyclechaos.com/wiki/Montesa_Cota_315_R"],
    ["Wikipedia", "https://en.wikipedia.org/"],
    ["Wikidata", "https://www.wikidata.org/"],
  ] },
  { title: "Bike type checks", note: "Used to check some of the types I wasn't sure about. I saw what these pages say in search results, but didn't read them in full.", items: [
    ["Wikipedia: Triumph Bonneville T120", "https://en.wikipedia.org/wiki/Triumph_Bonneville_T120"],
    ["Wikipedia: list of Triumph motorcycles", "https://en.wikipedia.org/wiki/List_of_Triumph_motorcycles"],
    ["Wikipedia: Harley-Davidson VRSC", "https://en.wikipedia.org/wiki/Harley-Davidson_VRSC"],
    ["Wikipedia: Ducati SportClassic", "https://en.wikipedia.org/wiki/Ducati_SportClassic"],
    ["Harley-Davidson: history of its touring bikes", "https://www.harley-davidson.com/us/en/content/expert-advice/harley-davidson-touring-motorcycle-history.html"],
    ["Motorcycle Cruiser: Harley-Davidson Road Glide", "https://motorcyclecruiser.com/harley-davidson-road-glide"],
    ["Motorrad und Reisen: Kymco Hipster 125", "https://www.motorradundreisen.de/motorraddatenbank/kymco/hipster-125-28704.html"],
    ["MotorcycleDB: Kymco Zing 125", "https://www.motorcycledb.com/model/3987/Kymco_Zing_125/"],
    ["Bikez: SYM Husky 125", "https://bikez.com/motorcycles/sym_husky_125_1999.php"],
    ["Autocar India: Royal Enfield Interceptor 650", "https://www.autocarindia.com/auto-features/royal-enfield-continental-gt-vs-interceptor-650-price-and-differences-explained-440940"],
    ["1000PS: Kawasaki ER-6f and ER-6n", "https://www.1000ps.com/en-gb/comparison/19140/kawasaki-er-6f-2016-vs-kawasaki-er-6n-2016"],
    ["1000PS: Yamaha WR125X and WR125R", "https://www.1000ps.com/en-gb/comparison/2376/yamaha-wr-125-x-2016-vs-yamaha-wr-125-r-2016"],
    ["KTM: 890 SMT", "https://www.ktm.com/en-int/models/sports-tourer/2026-ktm-890-smt/technical-specifications.html"],
    ["Autoevolution: Cagiva Gran Canyon 900", "https://www.autoevolution.com/moto/cagiva-gran-canyon-900-1999.html"],
  ] },
];
