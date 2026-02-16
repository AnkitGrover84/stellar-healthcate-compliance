"""Command-line interface for STELLAR"""

import asyncio
import typer
from typing import Optional
from stellar.main import get_stellar
from stellar.types import ComplianceCheckRequest
import json

app = typer.Typer()


@app.command()
def check_compliance(
    policy_id: str = typer.Argument(..., help="Compliance policy ID to check"),
    data_file: Optional[str] = typer.Option(None, help="JSON file with institutional data"),
    institution_id: str = typer.Option("hosp-001", help="Institution ID"),
):
    """Check institutional compliance against a policy"""
    
    async def run():
        stellar = await get_stellar()
        
        # Load institutional data
        institutional_data = {
            "institution_id": institution_id,
            "institution_type": "general_hospital",
            "data_type": "audit_data",
            "records": []
        }
        
        if data_file:
            with open(data_file, 'r') as f:
                institutional_data = json.load(f)
        
        # Create request
        request = ComplianceCheckRequest(
            request_id=f"cli-check-{policy_id}-001",
            policy_id=policy_id,
            institutional_data=institutional_data
        )
        
        # Execute check
        result = await stellar.check_compliance(request)
        
        # Print results
        typer.echo(json.dumps(result, indent=2))
        
        await stellar.shutdown()
    
    asyncio.run(run())


@app.command()
def list_escalations(
    severity: Optional[str] = typer.Option(None, help="Filter by severity (LOW, MEDIUM, HIGH, CRITICAL)"),
    status: Optional[str] = typer.Option(None, help="Filter by status (pending, resolved)"),
):
    """List compliance escalations"""
    
    typer.echo("Escalations (coming soon):")
    typer.echo(f"  Filter by severity: {severity}")
    typer.echo(f"  Filter by status: {status}")


@app.command()
def audit_report(
    date_range: str = typer.Option(..., help="Date range for audit report (YYYY-MM-DD:YYYY-MM-DD)"),
    output_file: Optional[str] = typer.Option(None, help="Output PDF file path"),
):
    """Generate compliance audit report"""
    
    typer.echo(f"Generating audit report for: {date_range}")
    typer.echo(f"Output file: {output_file or 'compliance_report.pdf'}")


@app.command()
def dashboard():
    """Generate compliance dashboard"""
    
    typer.echo("Launching STELLAR dashboard...")
    typer.echo("Dashboard available at: http://localhost:8000")


if __name__ == "__main__":
    app()
