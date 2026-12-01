# Wildlife of Schenck Forest and Umstead State Park

An interactive website showing what motion-triggered cameras recorded in two forests in the Raleigh, North Carolina area: where each animal turns up, when in the day it is active, how it has changed through the years, and how it relates to the number of people recorded on the trails, to tree canopy and to land cover.

**Live site:** `[add the GitHub Pages address here, for example https://your-username.github.io/your-repository/]`

The whole website is one file, `index.html`. It needs no installation and no server. Only the map backgrounds need an internet connection.

## What you can do on the site

- **Home** introduces the study, the two forests, how camera traps work, and the 12 animals.
- **Both sites, Schenck Forest and Umstead State Park** are the working pages. Pick an animal from the photo strip and explore:
  - **A heat map** of where the animal was recorded, with dots for the camera sites underneath it, so you can see where cameras were and where they were not (an optional shaded "sampled area" shows the ground within 250 m of a camera). Choose a street, topographic or aerial background, switch the park outlines on or off, and choose which years to include.
  - **Two map layers** from the National Land Cover Database, land cover and tree canopy, with an opacity slider and a switch for the heat layer.
  - **Two questions** for every animal, "How many did we detect at each site?" and "Where did we see at least one?" (each with its statistical name underneath), a **Time of day** switch for all times, day only or night only, and a **data-strength badge** that shows how much evidence there is for each animal.
  - **A yearly chart** with error bars (a 95% interval, left off for years with too few cameras) and a **daily activity chart**. Both charts can show a second animal next to the first (the choice applies to both and is kept in the shared link), and a **one-glance summary** with icons that shows whether people, tree canopy or forest type are linked to where the animal is found. The numbers behind the summary are under "For researchers".
  - **Downloads and sharing:** a CSV of each animal's yearly numbers, a printable one-page sheet per animal, and a "Copy link" button. The address in your browser changes as you explore, so any view can be shared.
- **About** has the full methods, quality checks, caveats, credits and a glossary that explains the terms in plain language. The working pages also have a "What do these words mean?" panel and short explanations when you hover over the switches.
- **English and Spanish.** Use the language buttons at the top right, or add `#es` to the web address to open the Spanish version (for example `https://your-address/#es`). Spanish is also chosen automatically when a visitor's browser is set to Spanish. Downloads and printed sheets follow the chosen language.
- **Accessible charts and map.** Every chart has a table version, and the map has a text version that says which part of each park an animal was detected in, with a table of the numbers. The page has skip links, keyboard-friendly tabs, spoken updates when the view changes, and reduced motion for people who ask for it. It passes automated accessibility checks (axe-core, WCAG 2.1 A and AA rules); it has not yet been tested with screen-reader users.

## The data

- **Collected by Dr. Roland Kays at NC State University and the North Carolina Museum of Natural Sciences.** Dr. Kays organized the data collection and runs the overarching project.
- **Sites:** Schenck Forest (managed by NC State University's College of Natural Resources) and William B. Umstead State Park (managed by NC State Parks). Some survey years were run under Snapshot USA, a nationwide camera-trap survey.
- **Size, as of the November 2026 build:** 261 camera sites (88 at Schenck Forest and 173 at Umstead), 21,543 camera-days, and 34,061 photo sequences of 12 animals. Survey years run from 2013 to 2026, with records through October 26, 2026. Not every year was surveyed at every park, and the About page lists them.
- **The 12 animals:** white-tailed deer, eastern gray squirrel, coyote, northern raccoon, Virginia opossum, eastern cottontail, gray fox, red fox, wild turkey (the only bird), southern flying squirrel, North American river otter and striped skunk.

## How the numbers are made

- **Sites.** Cameras within 50 m of each other in the same park are treated as one site, so a place can be followed across years.
- **Detections.** Each photo sequence counts as one detection, with no waiting period between detections of the same animal.
- **"How many did we detect at each site?"** is answered by the detection rate: detections per 100 camera-days (one camera recording for one day). It shows how much a place is used.
- **"Where did we see at least one?"** is answered by naive occupancy: the share of sites (or site-years) with at least one detection. It does not correct for animals that were present but not detected.
- **Day and night** use sunrise and sunset computed for Raleigh on each date.
- **Tests** use count models (negative binomial) for detection rate and yes-or-no models (logistic) for occupancy, and are repeated with people and with each camera's position on the map taken into account. Tree canopy and land cover are measured within 250 m of each site from the 2021 maps.

## Limits to keep in mind

- **Association, not cause.** The tests show whether two things go together, not why. Many animals and groups are tested, so some patterns will look clear by chance. Treat the results as exploratory.
- **The land cover and tree canopy maps are from 2021 only,** but the cameras ran from 2013 to 2026. They are used for every survey year.
- **The park outlines are not all equally exact.** The Umstead outline is NC State Parks boundary data. The Schenck Forest outline was traced from a 2009 map and fitted to the camera sites, so it is approximate.
- **Camera positions are rounded.** Camera sites are drawn as dots at positions rounded to about 100 m and kept inside the park outlines, so a dot can be up to about 100 m from the real camera.
- **Rare animals** (river otter, striped skunk, and to a lesser degree wild turkey, flying squirrel and red fox) have too few detections for reliable patterns.

The About tab has the complete list of caveats and quality checks.

## Credits

| What | Source |
| --- | --- |
| Camera-trap data collection and the overarching project | Dr. Roland Kays, NC State University and the North Carolina Museum of Natural Sciences |
| Camera-trap records | Schenck Forest (NC State University College of Natural Resources) and William B. Umstead State Park (NC State Parks), including years run under Snapshot USA |
| Species photos | Snapshot USA 2026 camera traps `[individual photographer credits to be added]` |
| Species descriptions | North Carolina Wildlife Resources Commission, summarized in our own words, with links on each animal |
| Land cover map | U.S. Geological Survey, Annual NLCD Collection 1 (ver. 1.2), Land Cover product, 2021 (full citation below) |
| Tree canopy map | USDA Forest Service, NLCD Tree Canopy Cover, 2021, distributed by the Multi-Resolution Land Characteristics Consortium (full citation below) |
| Umstead State Park outline | NC State Parks boundary data |
| Schenck Forest outline | Traced from a 2009 map by Mohamed Awad (NR-531 course data) supplied by the project team |
| Background maps | U.S. Geological Survey (topographic and aerial) and OpenStreetMap contributors (street; full citation below) |
| Software | Leaflet 1.9.4 and Leaflet.heat 1.0.1 (Volodymyr Agafonkin and contributors, BSD licenses), Chart.js 4.4.1 (MIT license) |

## Full citations

- U.S. Geological Survey, 2024, Annual NLCD Collection 1 Science Products (ver. 1.2, June 2026), Land Cover product, 2021: U.S. Geological Survey data release, https://doi.org/10.5066/P94UXNTS.
- U.S. Department of Agriculture, Forest Service, National Land Cover Database (NLCD) Tree Canopy Cover, conterminous United States, 2021 (file label Annual_NLCD_TCC_2021_CU_C1V2): Forest Service Geospatial Office, distributed by the Multi-Resolution Land Characteristics Consortium, https://www.mrlc.gov/data/type/nlcd-tree-canopy-cover.
- OpenStreetMap contributors. OpenStreetMap database [PostgreSQL via API]. OpenStreetMap Foundation: Cambridge, UK; 2026 [cited 30 Nov 2026]. © OpenStreetMap contributors. Available under the Open Database Licence from: openstreetmap.org.

## Privacy

This website does not use cookies, analytics or tracking, and it stores nothing in your browser. The map backgrounds come from the U.S. Geological Survey and OpenStreetMap, which see your IP address when your browser asks them for map tiles, as any web map would. The service that hosts the website can see it too.

## Using this site and citing it

- **Website created by** Will Harrod and Luuk Breeker. Copyright 2026 Will Harrod and Luuk Breeker.
- **License:** `[to be decided before sharing widely]`
- **Suggested citation:** `[Harrod, W., and Breeker, L. (2026). Wildlife of Schenck Forest and Umstead State Park [website]. Camera-trap data collected by R. Kays, NC State University and the North Carolina Museum of Natural Sciences. address]`
- **Questions or corrections:** `[add a contact]`

## About this repository

This repository holds the finished website (`index.html`), two small image files that go with it (`apple-touch-icon.png` for phone home screens and `social-preview.png`, the card shown when the link is shared), and this file. The raw camera records and the data-processing scripts are not included. To update the site, replace `index.html`.
