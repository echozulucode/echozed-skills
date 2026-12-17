# Lemonade Stand | dense worked brief

**Audience:** a teammate prototyping a neighborhood park kiosk sim. **Key question:** how do forecast and customer mix change what the player sets up and does on the same stand layout? **Status:** fictional design proposals, not a validated balance spec. **Format:** landscape tabloid or A3 candidate; choose the actual page with the user if their target differs.

For substantial screen-first work, see the [illustrated working board](atlas/README.md). This older example shows the smaller print-style treatment.

## Example files

- [Editable OnePage source](lemonade-stand.opd)
- [Tabloid landscape PDF](lemonade-stand.pdf) and [PNG preview](lemonade-stand.png)

Windows OnePage beta.11 reopened the source with 141 native objects and 7 attached connectors. The PDF and PNG were exported from that saved file without warnings. Fit-to-page review caught two day-loop labels wrapping against the edge in the draft; the final uses shorter verbs. A separate CLI edit changed Jo to a three-cup order and revised the persona, player response, rule and worked trace; all other native objects, connector endpoints and the original file were unchanged. This checks local editability and consistency, not automatic reflow, balance, or comprehension in a timed user test.

## Sheet composition

| Placement | What it should say | Why it earns the space |
| --- | --- | --- |
| Center, dominant | Top-down park: Entry → Queue → Counter → Exit, with Prep feeding Counter; When placed, the canopy covers Queue, not Entry. Place waves/arrivals at Entry, wait at Queue, serve at Counter. Below it, Forecast → Prep → Serve / learn → Next day. | Space explains traffic and the loop explains what the player changes, and when. Do not make the two sets of arrows look equivalent. |
| Left | Weather comparison with demand, ice and queue effects. Below it, matched small views of the same kiosk for clear, hot and rain, with ice/canopy/wait-space cues and captions. | See what changes without relearning the map. |
| Right | Three named customers with trait, behavior and player response. | Names anchor different mechanics; they are not filler portraits. |
| Bottom | Three rules and two short scenario traces. | A teammate can build or challenge the rules without guessing what arrows mean. |

## Weather table

| ID | Weather | Arrivals | Ice pressure | Queue effect |
| --- | --- | --- | --- | --- |
| W1 | Clear | Steady | Normal | Standard patience |
| W2 | Hot | Busy | High | Standard patience; ice can exhaust |
| W3 | Rain | Fewer | Normal | Exposed waiters lose patience faster |

Keep the three representative park views fixed in orientation and landmarks. Show an open wait area in W1, ice/restock cue in W2, and canopy/covered footprint in W3. Label them even if the scene art is recognizable. “Busy,” “fewer,” and “faster” are relative design intent, not promised numbers.

## Customers

| ID | Persona | Behavior | What the player can do |
| --- | --- | --- | --- |
| C1 | Mina, park regular | Waits longer than the other profiles | Keep the normal queue moving |
| C2 | Devon, hurried runner | Leaves earliest when the line stalls | Prep ahead to shorten counter service |
| C3 | Jo, family shopper | Orders two cups at once | Keep enough servings ready for the full order |

## Rules and readback

- **R1 • Serve first in line.** Check the whole order; serve only when enough stock is ready, otherwise wait for prep/restock. A full order consumes its number of servings. The hot-day pressure is a higher ice requirement per served cup; exact consumption is TBD.
- **R2 • Patience runs while waiting.** Exposure speeds patience loss in rain; the canopy protects only the queue area it covers. At exhausted patience, the customer leaves without a sale. Profile-specific patience still applies.
- **R3 • Close and learn.** Summarize served orders and walkaways; use that signal plus tomorrow's forecast to select stock and layout. No invented scoring, money or precise tuning needed.
- **Hot / Jo:** W2's ice pressure and C3's two-cup order meet at R1; if only one serving is ready, prep, don't record a sale.
- **Rain / Devon:** W3 plus short patience and an exposed spot can cause an R2 walkaway; try placing the canopy over the waiting area, not a fictional increase in customer patience.

For review, ask a reader to point to where rain affects gameplay, why one serving does not complete Jo's order, and what the player learns after closing. A visually clean answer fails if the map implies the canopy covers Entry, a table invents balance numbers, or a second serving/leave condition is lost. Try a separate revision that extends the canopy to Entry; update only the relevant map, rain view, rule and rain trace. This is a benchmark brief, not proof of model performance.
