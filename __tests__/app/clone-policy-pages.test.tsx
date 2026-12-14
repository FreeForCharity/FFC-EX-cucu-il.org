import React from 'react'
import { render, screen } from '@testing-library/react'
import '@testing-library/jest-dom'
import CookiePolicy from '../../src/app/cookie-policy/page'
import DonationPolicy from '../../src/app/donation-policy/page'
import SecurityAcknowledgements from '../../src/app/security-acknowledgements/page'
import TermsOfService from '../../src/app/terms-of-service/page'
import VulnerabilityDisclosurePolicy from '../../src/app/vulnerability-disclosure-policy/page'
import Footer from '../../src/components/footer'
import { siteConfig } from '../../src/lib/site.config'

// This repo is a static clone of the charity's live site: the cloned pages own
// "/" and "/privacy-policy", so the template's tests for those routes are parked
// (see _disabled_template_routes/). The FFC policy pages that the clone does not
// have are still built from the template; these tests keep them rendering.
describe('FFC policy pages kept beside the clone', () => {
  it.each([
    ['Cookie Policy', CookiePolicy],
    ['Donation Policy', DonationPolicy],
    ['Terms of Service', TermsOfService],
  ])('%s renders its heading', (heading, Page) => {
    render(<Page />)
    expect(screen.getAllByRole('heading', { level: 1 })[0]).toHaveTextContent(heading)
  })

  it('Security Acknowledgements renders', () => {
    render(<SecurityAcknowledgements />)
    expect(screen.getByRole('heading', { name: /Security Acknowledgements/ })).toBeInTheDocument()
  })

  it('Vulnerability Disclosure Policy renders its main landmark', () => {
    render(<VulnerabilityDisclosurePolicy />)
    expect(screen.getByRole('main')).toBeInTheDocument()
  })
})

describe('FFC footer', () => {
  it('names the charity and links the policy pages', () => {
    render(<Footer />)
    expect(document.body).toHaveTextContent(siteConfig.name)
    const hrefs = screen.getAllByRole('link').map((a) => a.getAttribute('href') || '')
    expect(hrefs.some((h) => h.includes('cookie-policy'))).toBe(true)
  })
})
