/**
 * ITSM Flight Deck — demo data teardown.
 *
 * Removes every incident tagged `correlation_id = itsm_flight_deck_demo`.
 * Run in the **global** scope (see seed-flight-deck-demo.js for why).
 *
 * `setWorkflow(false)` on delete keeps the incident business rules and
 * notifications from firing for records that only ever existed as demo data.
 */
var TAG = 'itsm_flight_deck_demo';

var gr = new GlideRecord('incident');
gr.addQuery('correlation_id', TAG);
gr.query();

var removed = [];
while (gr.next()) {
  removed.push(gr.getValue('number'));
  gr.setWorkflow(false);
  gr.deleteRecord();
}

gs.info(
  'FLIGHT_DECK_TEARDOWN removed ' +
    removed.length +
    ' rows: ' +
    removed.join(', ')
);
'see system log: FLIGHT_DECK_TEARDOWN';
