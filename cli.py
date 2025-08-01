#!/usr/bin/env python3
import typer
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import time
import logging

from app.models import GrammarCorrector, Paraphraser

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create console for rich output
console = Console()

# Initialize Typer app
app = typer.Typer(
    help="Command-line tool for grammar correction and text paraphrasing",
    add_completion=False
)

def load_grammar_model():
    """Load grammar correction model."""
    with console.status("Loading grammar correction model..."):
        try:
            return GrammarCorrector()
        except Exception as e:
            logger.error(f"Error loading grammar correction model: {e}")
            console.print(f"[bold red]Error loading grammar correction model: {e}[/bold red]")
            raise typer.Exit(code=1)

def load_paraphrase_model():
    """Load paraphrasing model."""
    with console.status("Loading paraphrasing model..."):
        try:
            return Paraphraser()
        except Exception as e:
            logger.error(f"Error loading paraphrasing model: {e}")
            console.print(f"[bold red]Error loading paraphrasing model: {e}[/bold red]")
            raise typer.Exit(code=1)

@app.command("correct")
def correct_grammar(
    text: str = typer.Argument(..., help="Text to correct"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed output")
):
    """Correct grammar errors in the provided text."""
    try:
        # Load model
        grammar_corrector = load_grammar_model()
        
        # Process text
        start_time = time.time()
        with console.status("Correcting grammar..."):
            corrected_text = grammar_corrector.correct(text)
        processing_time = time.time() - start_time
        
        # Display results
        if verbose:
            table = Table(title="Grammar Correction")
            table.add_column("Original", style="yellow")
            table.add_column("Corrected", style="green")
            table.add_row(text, corrected_text)
            
            console.print(table)
            console.print(f"Processing time: {processing_time:.2f} seconds")
        else:
            console.print(Panel(corrected_text, title="Corrected Text", border_style="green"))
        
    except Exception as e:
        logger.error(f"Error in grammar correction: {e}")
        console.print(f"[bold red]Error: {e}[/bold red]")
        raise typer.Exit(code=1)

@app.command("paraphrase")
def paraphrase_text(
    text: str = typer.Argument(..., help="Text to paraphrase"),
    type: str = typer.Option("short", "--type", "-t", help="Model type: 'short' or 'long'"),
    variations: int = typer.Option(1, "--variations", "-n", help="Number of variations to generate"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed output")
):
    """Paraphrase the provided text."""
    try:
        # Validate arguments
        if type not in ["short", "long"]:
            console.print("[bold red]Error: Type must be 'short' or 'long'[/bold red]")
            raise typer.Exit(code=1)
        
        if variations < 1 or variations > 5:
            console.print("[bold red]Error: Number of variations must be between 1 and 5[/bold red]")
            raise typer.Exit(code=1)
        
        # Load model
        paraphraser = load_paraphrase_model()
        
        # Process text
        start_time = time.time()
        with console.status(f"Paraphrasing text using {type} model..."):
            paraphrased_texts = paraphraser.paraphrase(
                text,
                model_type=type,
                num_return_sequences=variations
            )
        processing_time = time.time() - start_time
        
        # Display results
        if verbose:
            table = Table(title="Paraphrasing Results")
            table.add_column("Original", style="yellow")
            table.add_column("Paraphrased", style="green")
            
            for i, paraphrased in enumerate(paraphrased_texts):
                if i == 0:
                    table.add_row(text, paraphrased)
                else:
                    table.add_row("", paraphrased)
            
            console.print(table)
            console.print(f"Processing time: {processing_time:.2f} seconds")
        else:
            for i, paraphrased in enumerate(paraphrased_texts, 1):
                console.print(Panel(paraphrased, title=f"Paraphrased Version {i}", border_style="green"))
        
    except Exception as e:
        logger.error(f"Error in paraphrasing: {e}")
        console.print(f"[bold red]Error: {e}[/bold red]")
        raise typer.Exit(code=1)

@app.command("benchmark")
def benchmark(
    task: str = typer.Option(..., "--task", "-t", help="Task to benchmark: 'grammar' or 'paraphrase'"),
    model_type: str = typer.Option("short", "--model-type", "-m", help="Model type for paraphrasing: 'short' or 'long'"),
    num_sentences: int = typer.Option(5, "--num", "-n", help="Number of sample sentences to use")
):
    """Benchmark the models on sample sentences."""
    # Sample sentences for benchmarking
    sample_sentences = [
        "This are a mistake in this sentence.",
        "She dont like to going to the store.",
        "The book were wrote by the famous author.",
        "They was walking to the park yesterday.",
        "The children is playing in the garden.",
        "My brother have three car in his garage.",
        "We goes to the beach every summer.",
        "He don't want to eat vegetables.",
        "She have been working here since 2010.",
        "The students was tired after the exam."
    ]
    
    # Use only the requested number of sentences
    sample_sentences = sample_sentences[:num_sentences]
    
    if task == "grammar":
        try:
            # Load model
            grammar_corrector = load_grammar_model()
            
            # Run benchmark
            with console.status("Benchmarking grammar correction..."):
                results = grammar_corrector.benchmark(sample_sentences)
            
            # Display results
            table = Table(title="Grammar Correction Benchmark")
            table.add_column("Original", style="yellow")
            table.add_column("Corrected", style="green")
            table.add_column("Time (s)", style="cyan", justify="right")
            
            for result in results["results"]:
                table.add_row(
                    result["original"],
                    result["corrected"],
                    f"{result['time']:.2f}"
                )
            
            console.print(table)
            console.print(f"Average processing time: {results['average_time']:.2f} seconds")
            console.print(f"Total processing time: {results['total_time']:.2f} seconds")
            
        except Exception as e:
            logger.error(f"Error in grammar correction benchmark: {e}")
            console.print(f"[bold red]Error: {e}[/bold red]")
            raise typer.Exit(code=1)
            
    elif task == "paraphrase":
        try:
            # Load model
            paraphraser = load_paraphrase_model()
            
            # Run benchmark
            with console.status(f"Benchmarking {model_type} paraphrasing..."):
                results = paraphraser.benchmark(sample_sentences, model_type=model_type)
            
            # Display results
            table = Table(title=f"{model_type.capitalize()} Paraphrasing Benchmark")
            table.add_column("Original", style="yellow")
            table.add_column("Paraphrased", style="green")
            table.add_column("Time (s)", style="cyan", justify="right")
            
            for result in results["results"]:
                table.add_row(
                    result["original"],
                    result["paraphrased"][0],
                    f"{result['time']:.2f}"
                )
            
            console.print(table)
            console.print(f"Average processing time: {results['average_time']:.2f} seconds")
            console.print(f"Total processing time: {results['total_time']:.2f} seconds")
            
        except Exception as e:
            logger.error(f"Error in paraphrasing benchmark: {e}")
            console.print(f"[bold red]Error: {e}[/bold red]")
            raise typer.Exit(code=1)
    else:
        console.print("[bold red]Error: Task must be 'grammar' or 'paraphrase'[/bold red]")
        raise typer.Exit(code=1)

if __name__ == "__main__":
    app() 