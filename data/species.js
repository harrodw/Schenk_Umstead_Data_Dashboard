/*
  species.js  -  EDIT THIS FILE to change species text, photos or photo credits.
  - "img" is the card photo (may be a crop); "imgFull" opens when the photo is clicked.
  - "focus" is where the photo is anchored inside the card, as "x% y%".
  - "credit" is shown under the photo. It is blank until you tell me who to credit.
  - Descriptions are SHORT PARAPHRASES of the North Carolina Wildlife Resources Commission (NCWRC)
    species pages linked in "sources". Please check them against the live pages before publishing.
*/
window.SPECIES = [
  {
    key: "white_tailed_deer", name: "White-tailed deer", sci: "Odocoileus virginianus",
    img: "img/white_tailed_deer.jpg", imgFull: "img/white_tailed_deer_full.jpg", focus: "55% 62%", credit: "Snapshot USA 2026 camera trap",
    blurb: "Deer live in almost any habitat that offers food, water and cover, from creek bottoms and oak ridges to pine forest and farmland. The coat ranges from tan-brown to gray, with a white patch at the throat and large ears. They feed mostly around dawn and dusk but can be active at any hour, and they are increasingly common in residential areas.",
    sources: [["NCWRC species page", "https://www.ncwildlife.gov/species/white-tailed-deer"], ["NCWRC species profile (2017)", "https://ncwildlife.gov/media/1667/open"]]
  },
  {
    key: "gray_squirrel", name: "Eastern gray squirrel", sci: "Sciurus carolinensis",
    img: "img/gray_squirrel.jpg", imgFull: "img/gray_squirrel_full.jpg", focus: "40% 80%", credit: "Snapshot USA 2026 camera trap",
    blurb: "North Carolina's state mammal and its most common squirrel. It has grayish-brown fur, a pale belly and a bushy tail, and lives in rural, suburban and urban woodlots. Nuts and acorns are the staple food. Gray squirrels are active by day all year and build leaf nests.",
    sources: [["NCWRC species page", "https://www.ncwildlife.gov/species/gray-squirrel"]]
  },
  {
    key: "coyote", name: "Coyote", sci: "Canis latrans",
    img: "img/coyote.jpg", imgFull: "img/coyote_full.jpg", focus: "27% 72%", credit: "Snapshot USA 2026 camera trap",
    blurb: "About the size of a medium dog, with a long bushy black-tipped tail usually carried low. The coat is typically dark gray but can be blonde, red or black. Coyotes eat whatever is easy to find, including fruit, rodents, rabbits, birds, insects and carrion, and they live in farmland, forest and suburbs. They first appeared in North Carolina in the 1980s and are most active near sunrise and sunset.",
    sources: [["NCWRC species page", "https://www.ncwildlife.gov/species/coyote"]]
  },
  {
    key: "raccoon", name: "Northern raccoon", sci: "Procyon lotor",
    img: "img/raccoon.jpg", imgFull: "img/raccoon_full.jpg", focus: "45% 78%", credit: "Snapshot USA 2026 camera trap",
    blurb: "Easy to recognize by its black eye mask and black-ringed tail on a gray-brown coat. Raccoons are intelligent and adaptable, common in cities as well as forests, and many people have met one raiding a garbage can at night. Their paws are very sensitive, which they use when feeling for food.",
    sources: [["NCWRC species page", "https://www.ncwildlife.gov/species/raccoon"]]
  },
  {
    key: "opossum", name: "Virginia opossum", sci: "Didelphis virginiana",
    img: "img/opossum.jpg", imgFull: "img/opossum_full.jpg", focus: "50% 50%", credit: "Snapshot USA 2026 camera trap",
    blurb: "A house-cat-sized marsupial with a pointed nose, bare black ears and a gripping, nearly hairless tail. It has more teeth than any other North American mammal. Opossums are mostly nocturnal, eat a huge variety of foods (insects, snails, small rodents, carrion and fruit) and are highly resistant to rabies. When threatened they may 'play dead'.",
    sources: [["NCWRC species page", "https://www.ncwildlife.gov/species/virginia-opossum"]]
  },
  {
    key: "cottontail", name: "Eastern cottontail", sci: "Sylvilagus floridanus",
    img: "img/cottontail.jpg", imgFull: "img/cottontail_full.jpg", focus: "75% 86%", credit: "Snapshot USA 2026 camera trap",
    blurb: "Brown above with a fluffy white tail and often a white spot on the forehead. It is the most widely distributed of North Carolina's three native rabbits and does well near people, since yards offer food and cover. It eats herbaceous plants and the bark of shrubs and saplings, and is most active in early morning, late afternoon and at night.",
    sources: [["NCWRC species page", "https://www.ncwildlife.gov/index%2Ephp/species/eastern-cottontail-rabbit"]]
  },
  {
    key: "gray_fox", name: "Gray fox", sci: "Urocyon cinereoargenteus",
    img: "img/gray_fox.jpg", imgFull: "img/gray_fox_full.jpg", focus: "60% 62%", credit: "Snapshot USA 2026 camera trap",
    blurb: "North Carolina's only native fox; the red fox was brought from Europe in the early 1700s. The gray fox is somewhat smaller and darker than the red fox and, unlike it, can climb trees. It lives in all kinds of habitat across the state.",
    sources: [["NCWRC species page", "https://www.ncwildlife.gov/species/gray-fox"], ["NCWRC species profile", "https://ncwildlife.org/media/2183/open"]]
  },
  {
    key: "red_fox", name: "Red fox", sci: "Vulpes vulpes",
    img: "img/red_fox.jpg", imgFull: "img/red_fox_full.jpg", focus: "55% 60%", credit: "Snapshot USA 2026 camera trap",
    blurb: "Named for its red-orange coat: the tail, body and top of the head are yellow-orange to reddish-orange, the underside is pale, and the ear tips and lower legs are black. It is one of two fox species in North Carolina and is common across the state.",
    sources: [["NCWRC species page", "https://www.ncwildlife.gov/species/red-fox"]]
  },
  {
    key: "turkey", name: "Wild turkey", sci: "Meleagris gallopavo",
    img: "img/turkey.jpg", imgFull: "img/turkey_full.jpg", focus: "50% 50%", credit: "Snapshot USA 2026 camera trap",
    blurb: "The eastern wild turkey is the only subspecies in North Carolina. NCWRC reports the state's population grew from roughly 2,000 birds in 1970 to roughly 265,000 in 2015 (approximate figures; verify against the current NCWRC profile). Turkeys do best where forest and open land are mixed, and can run about 25 mph and fly up to about 55 mph.",
    sources: [["NCWRC species page", "https://ncwildlife.gov/species/wild-turkey"], ["NCWRC species profile", "https://ncwildlife.gov/media/1615/open"]]
  },
  {
    key: "flying_squirrel", name: "Southern flying squirrel", sci: "Glaucomys volans",
    img: "img/flying_squirrel.jpg", imgFull: "img/flying_squirrel_full.jpg", focus: "50% 50%", credit: "Snapshot USA 2026 camera trap",
    blurb: "A tiny, nocturnal squirrel with big dark eyes, weighing only 2 to 3 ounces. NCWRC calls it probably the most common mammal that people never see in North Carolina. It uses habitat much like the gray squirrel's and glides on a fold of skin stretching from wrist to ankle. Its calls are bird-like chirps, some too high for people to hear.",
    sources: [["NCWRC species page", "https://www.ncwildlife.gov/species/southern-flying-squirrel"]]
  },
  {
    key: "river_otter", name: "North American river otter", sci: "Lontra canadensis",
    img: "img/river_otter.jpg", imgFull: "img/river_otter_full.jpg", focus: "55% 88%", credit: "Snapshot USA 2026 camera trap",
    blurb: "A large, sleek member of the weasel family built for water: webbed feet, a thick tapered tail, small eyes and ears set high on the head, and dense waterproof dark-brown fur that is paler under the chin and belly. Otters are secretive and eat mostly fish and crayfish. Biologists released otters across western North Carolina from 1990 to 1995 to restore them to their historic range.",
    sources: [["NCWRC species page", "https://www.ncwildlife.gov/species/north-american-river-otter"]]
  },
  {
    key: "striped_skunk", name: "Striped skunk", sci: "Mephitis mephitis",
    img: "img/striped_skunk.jpg", imgFull: "img/striped_skunk_full.jpg", focus: "35% 72%", credit: "Snapshot USA 2026 camera trap",
    blurb: "About the size of a large house cat, black with white stripes that usually run down the back. A skunk stomps its feet and raises its tail as a warning before spraying, which it does only as a last resort. Skunks live in mixed woods, brush and fields, den in burrows, and hunt mostly at night or early morning, eating insects, worms, small rodents, eggs and berries.",
    sources: [["NCWRC species page", "https://www.ncwildlife.gov/species/striped-skunk"]]
  }
];
