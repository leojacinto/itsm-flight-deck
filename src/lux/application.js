import {navLayoutContext} from '@servicenow/aiux/aiux-components-nav';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import {FlightDeckTheme} from './theme.js';

/**
 * Sidebar definition. `path` is app-relative — the router prepends basePath.
 */
const NAV_ITEMS = [
  {icon: 'home', title: 'Flight deck', path: '/home'},
  {icon: 'list-outline', title: 'Incidents', path: '/list/incident'},
  {icon: 'document-outline', title: 'Changes', path: '/list/change_request'},
  {icon: 'alert-circle-outline', title: 'Problems', path: '/list/problem'}
];

/**
 * Collapses a record route back onto its list route so the sidebar keeps the
 * owning list highlighted while a record is open:
 *   /record/incident/<sys_id>  ->  /list/incident
 */
export function resolveActivePath(pagePath) {
  if (!pagePath) return '';
  const record = pagePath.match(/^\/record\/([^/]+)/);
  return record ? `/list/${record[1]}` : pagePath;
}

export default {
  appTheme: FlightDeckTheme,
  applicationLayout: 'aiux-nav-layout',

  setup(ctx) {
    const activePath = resolveActivePath(ctx?.pagePath);

    navLayoutContext.set({
      ...navLayoutContext.get(),
      appTitle: i18n.getMessage('ITSM Flight Deck'),
      features: {
        menus: false,
        logo: true,
        userSession: false,
        profile: true,
        helpPanel: true,
        chat: ctx?.chat?.enabled === true
      },
      items: NAV_ITEMS.map(item => ({
        icon: item.icon,
        title: i18n.getMessage(item.title),
        action: {type: 'navigate', path: item.path},
        ...(activePath === item.path && {active: true})
      })),
      defaultLogoFull: 'servicenow',
      defaultLogoIcon: 'servicenow'
    });
  },

  teardown() {
    navLayoutContext.set({
      items: [],
      defaultLogoFull: null,
      defaultLogoIcon: null
    });
  }
};
