import { Record, UiPage } from '@servicenow/sdk/core'

/**
 * ITSM Flight Deck lab guide — three UI Pages.
 *
 *   x_snc_itsm_flightd_lab.do          public, open    — the exercise sequence
 *   x_snc_itsm_flightd_lab_build.do    public, gated   — full build per exercise
 *   x_snc_itsm_flightd_lab_answers.do  public, gated   — answer key
 *
 * The two gated pages evaluate the `key` request parameter in Jelly before
 * rendering anything, so protected content never reaches the browser without
 * the password. Public access is a `sys_public` row per page, keyed on the
 * endpoint name without the `.do` suffix.
 *
 * `direct: true` means each page returns its own full HTML document rather
 * than being wrapped in platform chrome.
 */

UiPage({
    $id: Now.ID['lab-page-sequence'],
    endpoint: 'x_snc_itsm_flightd_lab.do',
    category: 'general',
    direct: true,
    description: 'ITSM Flight Deck lab: the four-exercise sequence. Public.',
    html: Now.include('../server/lab/lab.html'),
})

UiPage({
    $id: Now.ID['lab-page-build'],
    endpoint: 'x_snc_itsm_flightd_lab_build.do',
    category: 'general',
    direct: true,
    description:
        'ITSM Flight Deck lab: full build per exercise. Password gated for lab admins.',
    html: Now.include('../server/lab/lab-build.html'),
})

UiPage({
    $id: Now.ID['lab-page-answers'],
    endpoint: 'x_snc_itsm_flightd_lab_answers.do',
    category: 'general',
    direct: true,
    description:
        'ITSM Flight Deck lab: answer key and marking guidance. Password gated for lab admins.',
    html: Now.include('../server/lab/lab-answers.html'),
})

Record({
    $id: Now.ID['lab-public-sequence'],
    table: 'sys_public',
    data: {
        page: 'x_snc_itsm_flightd_lab',
        active: 'true',
    },
})

Record({
    $id: Now.ID['lab-public-build'],
    table: 'sys_public',
    data: {
        page: 'x_snc_itsm_flightd_lab_build',
        active: 'true',
    },
})

Record({
    $id: Now.ID['lab-public-answers'],
    table: 'sys_public',
    data: {
        page: 'x_snc_itsm_flightd_lab_answers',
        active: 'true',
    },
})
