# Are you in the Pale Blue Dot?

## We went back to Voyager 1's raw frames to find out who, if anyone, is in humanity's most famous photo of itself. The answer: almost certainly nobody, and here is who came closest.

*By Grzegorz Kot, with AI assistance (Claude, Anthropic) for the analysis, independent review and drafting. Data, code and full method: [github.com/grzeskot/pale-blue-selfie](https://github.com/grzeskot/pale-blue-selfie)*

---

On 14 February 1990, Valentine's Day, Voyager 1 turned its camera back towards home. It was 6 billion kilometres away, far beyond the orbit of Neptune, and it was about to stop taking pictures for good. Among the last frames it shot was a speck of light caught in a band of scattered sunlight: Earth.

Carl Sagan, who had pushed NASA to take the picture, called it the [Pale Blue Dot](https://science.nasa.gov/resource/voyager-1s-pale-blue-dot). "That's here. That's home. That's us," he wrote in his 1994 book of the same name. Everyone you have ever heard of, he said, lived out their lives on that mote of dust.

It is a beautiful thought. But it raises a very literal question. The dot is made of light that bounced off Earth: off oceans, clouds, deserts, rooftops. And, in principle, off people. **Is anybody actually *in* the Pale Blue Dot?** Could a fisherman, a commuter or a child on a beach have reflected one of the photons that Voyager caught?

We decided to find out. Not with a back-of-the-envelope guess, but by going back to the original raw data, redoing the geometry with NASA's own navigation files, measuring Earth's light pixel by pixel and counting. Every step, every source and every line of code is public, and an independent reviewer recomputed all the results with separate code before we wrote a word of this article.

Here is what we found.

> ## Were you in the Pale Blue Dot? A one-minute check
>
> **1. When.** Voyager's clock (*spacecraft event time*) says the three exposures were taken on 14 February 1990 at
> 04:48, 04:51 and 04:54 UTC. But that is when the light *arrived* at Voyager. It had left Earth 5 hours 36 minutes
> 38 seconds earlier. What counts on Earth is:
>
> | Frame | At Voyager (UTC, 14 Feb 1990) | Light left Earth (UTC, **13 Feb 1990**) | Exposure |
> |---|---|---|---|
> | Violet | 04:48:33 | **23:11:55** | 0.72 s |
> | Green | 04:51:45 | **23:15:07** | 0.72 s |
> | Blue | 04:54:57 | **23:18:19** | 0.48 s |
>
> Three snapshots, each under a second, in a six-minute window: **13 February 1990, 23:12–23:18 UTC**.
>
> **2. Where.** You must have been in daylight *and* on the side of Earth facing Voyager. In local time that was:
>
> | Place | Local time | On the "good side"? |
> |---|---|---|
> | Tokyo, Osaka, Seoul | Wed 14 Feb, 08:12–08:18 | yes |
> | Shanghai, Taipei, Manila, Perth | Wed 14 Feb, 07:12–07:18 | yes, Sun low |
> | Hong Kong | Wed 14 Feb, 07:12–07:18 | just risen |
> | Beijing | Wed 14 Feb, 07:12–07:18 | no, a few minutes too early |
> | Jakarta | Wed 14 Feb, 06:12–06:18 | just risen |
> | Bangkok, Hanoi | Wed 14 Feb, 06:12–06:18 | no, still dark |
> | Singapore, Kuala Lumpur | Wed 14 Feb, 07:12–07:18 | no, still dark |
> | Sydney, Melbourne (summer time) | Wed 14 Feb, 10:12–10:18 | yes |
> | Auckland (summer time) | Wed 14 Feb, 12:12–12:18 | yes, Voyager low in the sky |
> | Honolulu | **Tue 13 Feb**, 13:12–13:18 | yes, Voyager very low |
> | Europe, Africa, India, the Americas (except Hawaii and part of Alaska) | | no: night, or Voyager below the horizon |
>
> **3. Outdoors.** Under a roof, the sunlight you reflected could not reach Voyager.
>
> **4. Clear sky.** Thick cloud blocks most of the light, both ways.
>
> All four? Then your chance of being in the picture was roughly **1 in 3 to 5 billion** in Australia or Japan,
> and 1 in 20 billion or less near the sunrise line in China and South-East Asia (see the table in section 4).
> Not great odds. But not zero.
>
> ### What if you were on the night side?
>
> Half of the planet was not facing Voyager at all: almost all of the Americas, the Atlantic, western Europe and
> western Africa. There the chance was **exactly zero**, because Earth itself was in the way. Surprisingly, a large
> part of the night side *did* face Voyager: India, the Middle East, East Africa, eastern Europe (Voyager was 5° above
> the horizon in Kraków, at 00:12 local time), and Beijing, Bangkok or Singapore before sunrise. There your odds scale
> roughly with how brightly you were lit:
>
> | Lit by | Light on you | Compared with sunshine (~100,000 lux) | Rough odds of being in the picture |
> |---|---|---|---|
> | Moonlight (Moon 4 days past full, ~80 % lit) | ~0.1–0.2 lux | ~6 orders of magnitude less | ~1 in 10¹⁶–10¹⁷ |
> | A street lamp | ~10–50 lux | ~3–4 orders of magnitude less | ~1 in 10¹³–10¹⁴ |
> | Starlight only | ~0.0001 lux | ~9 orders of magnitude less | ~1 in 10¹⁹ |
>
> *A rough estimate from illuminance ratios alone, scaled from the daylight result of about 1 in 18 billion. It is
> not part of the analysis and ignores the Moon's position, lamp spectra and geometry.*

## 1. Earth was more than half lit

The Pale Blue Dot is not one photograph but three, taken a few minutes apart through violet, blue and green filters and combined into a colour image. The raw frames still sit in NASA's Planetary Data System, and NASA's navigation team (NAIF) publishes Voyager's reconstructed path through space. Put the two together and you can tell exactly what Voyager was looking at.

At the moment of the first exposure Voyager 1 was **40.48 astronomical units from Earth: 6.055 billion kilometres, or 3.76 billion miles**. Light took 5 hours and 37 minutes to make the trip.

From that distance Earth was just 0.43 arcseconds across, about a quarter of one pixel of Voyager's narrow-angle camera. Enlarge it, though, and you would not see a thin crescent. According to JPL's own ephemeris service, Horizons, the Sun, Earth and Voyager formed an angle of 82.5°, so **56.5 % of Earth's visible disk was sunlit**: slightly more than half, like the Moon a day or two after first quarter. Our own calculation gives the same number.

You can check this with school geometry. Voyager was 40.48 AU from Earth but only 40.36 AU from the Sun, so Earth sat slightly *behind* the Sun as seen from the spacecraft, and Voyager saw a little more than half of Earth's day side. It was also 33° above the plane of the planets, so it was not looking back at Earth's night side.

![Earth as Voyager 1 saw it, enlarged, with the real cloud cover of that hour](../../figures/earth_from_voyager.png)

*Left: Earth as it would have looked to Voyager 1 if its camera could zoom in, rendered from the exact geometry, with real cloud cover from NOAA satellite archives. Right: the same Earth at true scale, inside a 5 × 5 pixel patch of the camera.*

The sunlit part that Voyager saw covered East Asia and the western Pacific. Australia was in full daylight, as were Japan, the Philippines, Papua New Guinea and most of Indonesia. The line between night and day ran down through eastern China: the Sun had just risen in Shanghai, while Beijing was just before sunrise.

## 2. The centre of the dot is in the South China Sea

If you drew a straight line from Voyager to the centre of Earth, where would it hit the ground?

The answer is **11.31° N, 116.09° E**, in the South China Sea, west of the Philippine island of Palawan. It was 6:42 in the morning there, local solar time, just after sunrise. Earth turned a little during the three exposures, so the spot drifted west by 1.6° of longitude, staying out at sea.

There is a nice twist in the calendar, too. The light in the picture left Earth at about 23:12 UTC on **13 February**. In East Asia and Australia that was already the morning of **14 February**. So the Pale Blue Dot is not only a photo taken on Valentine's Day. It is a photo *of* Valentine's Day morning across Asia and Australia.

We checked these coordinates two independent ways: NASA's navigation files and JPL's Horizons ephemeris service agree to better than a thousandth of a degree.

## 3. Just under half a million photons

How much of Earth's light did Voyager actually catch?

We found Earth in each of the three raw frames, sitting on one of the streaks of scattered sunlight, just as NASA's original caption describes. It is faint: in each frame Earth's signal is only about three to four times the background noise. To be sure we were measuring Earth and not a camera blemish, we ran four independent checks, including whether its brightness in the three colours matches what Earth is known to reflect. It does.

Then we turned the brightness into photons, using the camera's calibration published by the Voyager imaging team in 1981 and checked against Jupiter, which the same camera photographed 20 minutes earlier.

The result: **at most about 470,000 photons** of Earth's light could have been registered by Voyager's camera across all three frames. That is an upper limit, because the detector did not respond to every photon that reached it.

Half a million photons. That is the whole of humanity's portrait.

## 4. So, were you in it?

Now to the selfie question. Imagine you were standing outdoors somewhere on Earth's "good side", the part that was both in daylight and facing Voyager. Sunlight hits you and bounces off in all directions. A vanishingly small fraction heads towards Voyager. What are the odds that at least one of *your* photons is among the 470,000?

To answer this we modelled a person as a simple standing figure with a realistic size and reflectivity, placed this figure in turn on every half-degree square of the planet, worked out how much sunlight it would scatter towards Voyager from there, followed that light through the atmosphere, and fed it through the same camera model. Because people come in different sizes and clothes, and the air was more or less hazy, we ran the calculation 400 times with different assumptions and took the middle value.

The answer, averaged over everyone living on the good side:

> **About 1 in 18 billion.**
> (Plausible range: 1 in 9 billion to 1 in 34 billion.)

Treat this as an order-of-magnitude estimate. Some effects we could not pin down would lower it (the detector did not respond to every photon), others would raise it (we ignored the blue skylight that also lights you up, worth up to a factor of two near sunrise). That is roughly 60 times less likely than winning the US Powerball jackpot (1 in 292 million), and more than a thousand times less likely than hitting the jackpot in a classic 6-from-49 lottery (1 in 14 million).

The odds were not the same everywhere. Most people on the good side lived near the sunrise line, in eastern China, Java and the Philippines, where the Sun was low and its light had to cross a lot of air. They had the worst odds. People in Australia and Japan, with the Sun well up, did better:

| Place | Chance of being "in" the Pale Blue Dot (if outdoors) |
|---|---|
| Best inhabited spot: coast of South Australia / western Victoria | about 1 in 3 billion |
| Sydney (about 10 a.m. local time) | about 1 in 3.4 billion |
| Perth | about 1 in 5 billion |
| Tokyo | about 1 in 5 billion |
| Manila | about 1 in 21 billion |
| Shanghai | about 1 in 21 billion |
| Jakarta | about 1 in 100 billion |
| Hong Kong | about 1 in 125 billion |
| Beijing | near zero: the Sun had not yet risen, only twilight |

Manila is a surprise. Voyager was almost directly overhead there, yet the odds are low. Seen from straight above, a standing person shows only the top of their head and shoulders, which is not much of a mirror.

## 5. The verdict: probably nobody

About 1.05 billion people, a fifth of the 5.3 billion alive in 1990, lived on the good side. Multiply their numbers by their odds and you get the expected number of people in the picture.

If every one of them had been standing outdoors under a clear sky, the answer would be **0.06 people**: about a 1-in-18 chance that the Pale Blue Dot contains a human being at all.

But it was early morning on a Wednesday for most of them. Many were still indoors, and the satellite archives show plenty of cloud over Asia that hour. Allow for that and the expected number drops to **about 0.005**: roughly **a 1-in-200 chance** that anybody at all is in the photo.

So in all likelihood, the Pale Blue Dot is a portrait of oceans, clouds and land, and not of a single one of us. Sagan's words survive the arithmetic, though. Every person he wrote about lived on that dot. They simply were not the ones who lit it up.

## What we corrected along the way

Redoing the analysis from scratch turned up a few details that are commonly repeated but wrong:

* **Earth was more than half lit.** The original 1990 press caption, still used on NASA's Photojournal, says "Earth was a crescent only 0.12 pixel in size". It gives no basis for this and appears to be a simplification. JPL Horizons gives 56.5 % lit. The "0.12 pixel" is about half of Earth's true diameter of 0.23 pixel; the same caption gives Venus as 0.11 pixel, also half its true 0.22 pixel.
* **The distance was 3.76 billion miles** (6.06 billion km), not "more than 4 billion miles" as the 1990 press caption says (NASA's 2020 remaster gives the correct value, about 3.8 billion miles).
* **The exposure times are often swapped.** According to the spacecraft's own records, the green frame was exposed for 0.72 s and the blue one for 0.48 s, not the other way round.
* **A trap for anyone repeating this work:** the modern archive labels of these frames give the wrong date (1979). Using them produces a completely wrong geometry, which may explain why some earlier attempts gave inconsistent answers.

## How sure are we?

The geometry is rock solid: two independent NASA sources agree to a thousandth of a degree. The photon count is uncertain by roughly ±30 % from noise and ±20 % from calibration. The probabilities depend on assumptions about people (size, clothing, posture) and the atmosphere, which together are uncertain by about a factor of two to three. That is why we quote ranges. None of these uncertainties changes the conclusion: the chance that any given person is in the Pale Blue Dot is measured in billions to one.

Everything needed to check or improve this work, from the raw NASA frames to the population maps and every assumption, is in the open repository. If you find a mistake, tell us.

## Find out more

* NASA: [Voyager 1's Pale Blue Dot](https://science.nasa.gov/resource/voyager-1s-pale-blue-dot) (the original image, PIA00452)
* NASA/JPL: [Pale Blue Dot Revisited](https://www.jpl.nasa.gov/images/pia23645-pale-blue-dot-revisited), the 2020 reprocessed version for the photo's 30th anniversary (PIA23645)
* NASA: [The "Family Portrait"](https://science.nasa.gov/resource/first-ever-solar-system-family-portrait-1990), the 60-frame mosaic of the Solar System that the Pale Blue Dot belongs to
* NASA/JPL: [How the Family Portrait was unveiled in 1990](https://www.jpl.nasa.gov/news/vintage-nasa-see-voyagers-1990-solar-system-family-portrait-debut/)
* Carl Sagan, *Pale Blue Dot: A Vision of the Human Future in Space* (Random House, 1994)
* This analysis: [github.com/grzeskot/pale-blue-selfie](https://github.com/grzeskot/pale-blue-selfie), full method in [`docs/METHODS.md`](../../docs/METHODS.md)
