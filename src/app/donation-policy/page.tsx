import Link from 'next/link'
import type { Metadata } from 'next'
import { siteConfig } from '@/lib/site.config'
import { pageMetadata } from '@/lib/pageMetadata'
import ContactDetails from '@/components/policy/ContactDetails'

const EFFECTIVE_DATE = 'December 25, 2026'

export const metadata: Metadata = pageMetadata({
  title: 'Donation Policy',
  description: `Donation Policy for ${siteConfig.name}`,
  path: '/donation-policy',
})

const h2 = 'font-[var(--font-faustina)] text-[32px] leading-[40px] mt-8 mb-4'

/** This website takes no donations, so the policy says that and promises nothing else. */
export default function DonationPolicy() {
  const name = siteConfig.name

  return (
    <main id="main-content" className="ffc-container py-16">
      <div className="max-w-4xl mx-auto">
        <h1 className="font-[var(--font-faustina)] text-[48px] leading-[60px] mb-8">
          {name} Donation Policy
        </h1>

        <div className="prose max-w-none font-[var(--font-lato)] text-[18px] leading-[28px]">
          <p>
            <strong>Effective Date:</strong> {EFFECTIVE_DATE}
          </p>

          <h2 className={h2}>Donations on This Website</h2>
          <p>
            This website does not take donations or any other payments, and it never asks for card
            or bank details.
          </p>

          <h2 className={h2}>Giving in Person</h2>
          <p>
            If you give money or goods to {name} at an event or a meeting, please ask there how the
            gift will be used, whether you can have a receipt and whether the gift is
            tax-deductible.
          </p>

          <h2 className={h2}>Privacy</h2>
          <p>
            Our <Link href="/privacy-policy">Privacy Policy</Link> explains how this website handles
            personal information.
          </p>

          <h2 className={h2}>Changes to This Policy</h2>
          <p>If {name} starts to take donations on this website, we will update this page first.</p>

          <h2 className={h2}>Contact Us</h2>
          <p>For questions about this policy, please contact us:</p>
        </div>
        <ContactDetails />
      </div>
    </main>
  )
}
