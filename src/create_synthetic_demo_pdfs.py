from pathlib import Path

import pymupdf


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_ROOT = PROJECT_ROOT / "dataset"
SYNTHETIC_NOTICE = (
    "SYNTHETIC DEVELOPMENT SAMPLE - NOT A REAL INSURANCE POLICY OR LOAN AGREEMENT\n"
    "For software testing and classroom demonstration only. No real company or person.\n\n"
)

SAMPLES = {
    "health_insurance": [
        "Health coverage summary. A fictional member reviews medical benefits, covered "
        "hospital services, provider network access, annual premium, deductible, and "
        "claim submission steps. This sample describes general health insurance topics "
        "and grants no coverage or benefits.",
        "Medical plan overview. The imaginary plan explains member eligibility, clinic "
        "visits, prescription coverage, coinsurance, out-of-pocket limits, and how a "
        "health insurance claim may be reviewed. This text is a nonbinding software "
        "sample with no real policy terms.",
        "Health benefits information sheet. A fictional policyholder checks preventive "
        "care, emergency treatment, hospital admission, network providers, monthly "
        "premium, and deductible information. The document is synthetic and is not "
        "evidence of insurance or an active medical plan.",
        "Example medical coverage note. The sample discusses health insurance enrollment, "
        "covered services, exclusions, member ID, claim forms, and reimbursement review. "
        "All details are invented for a classification demonstration; no insurer or "
        "healthcare service is represented.",
        "Fictional health plan guide. Topics include medical benefits, dependent "
        "enrollment, preventive visits, pharmacy coverage, annual deductible, and "
        "insurance claim status. This development-only text is not a genuine contract "
        "and should not be used to make coverage decisions.",
    ],
    "loan_agreement": [
        "Loan repayment summary. A fictional borrower reviews principal, annual interest "
        "rate, installment amount, payment due date, repayment schedule, and account "
        "balance. This synthetic note is not a binding loan agreement and creates no "
        "financial obligation.",
        "Example credit terms overview. An imaginary lender describes a loan amount, "
        "borrower, interest calculation, monthly repayment, maturity date, and late "
        "payment process. This sample contains no real lender, customer, or enforceable "
        "contract terms.",
        "Fictional financing information sheet. The topics include principal balance, "
        "loan repayment schedule, fixed interest, installment due dates, early payment, "
        "and outstanding amount. It is a software test document, not a genuine lending "
        "offer or agreement.",
        "Synthetic borrower account note. A made-up credit example lists disbursement, "
        "loan principal, repayment period, interest charge, payment receipt, and remaining "
        "balance. No actual loan is offered, approved, or documented by this sample.",
        "Sample loan schedule overview. An invented borrower considers monthly payments, "
        "interest rate, amortization, due date, principal reduction, and final repayment. "
        "This text is solely for model development and is not a real agreement or legal "
        "financial document.",
    ],
    "vehicle_insurance": [
        "Vehicle coverage summary. A fictional car owner reviews automobile insurance, "
        "collision coverage, liability protection, vehicle registration, repair estimate, "
        "premium, and accident claim steps. This synthetic sample provides no real "
        "coverage or insurance contract.",
        "Example auto policy information. The imaginary vehicle record discusses a car, "
        "driver, policy term, comprehensive cover, road accident, damage inspection, "
        "repair shop, and claim review. It is not a genuine policy or proof of insurance.",
        "Fictional motor insurance note. Topics include vehicle identification, auto "
        "insurance premium, third-party liability, collision damage, roadside assistance, "
        "and claim documents. All information is invented for software testing only.",
        "Synthetic automobile claim overview. A made-up driver reports vehicle damage "
        "after a road incident and reviews insurer notification, repair assessment, "
        "deductible, and claim status. This sample does not describe a real accident or "
        "provide actual insurance.",
        "Sample vehicle policy guide. The invented document mentions car insurance, "
        "registered vehicle, comprehensive protection, liability limit, renewal premium, "
        "garage repair, and accident claim processing. It is not a real agreement, policy, "
        "or coverage guarantee.",
    ],
}


def create_sample_pdf(path: Path, body: str) -> None:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_textbox(
        pymupdf.Rect(48, 48, 545, 790),
        SYNTHETIC_NOTICE + body,
        fontsize=11,
        fontname="helv",
        lineheight=1.35,
    )
    document.save(path)
    document.close()


def create_synthetic_demo_pdfs() -> list[Path]:
    created: list[Path] = []
    for category, examples in SAMPLES.items():
        category_dir = DATASET_ROOT / category
        category_dir.mkdir(parents=True, exist_ok=True)
        for index, body in enumerate(examples, start=1):
            output_path = category_dir / f"synthetic_demo_{index:02}.pdf"
            if output_path.exists():
                raise FileExistsError(
                    f"Refusing to overwrite an existing demo PDF: {output_path}"
                )
            create_sample_pdf(output_path, body)
            created.append(output_path)

    print(f"Created {len(created)} clearly labeled synthetic demo PDFs.")
    print("These samples are for pipeline testing only, not meaningful model evaluation.")
    for path in created:
        print(path.relative_to(PROJECT_ROOT))
    return created


if __name__ == "__main__":
    create_synthetic_demo_pdfs()
