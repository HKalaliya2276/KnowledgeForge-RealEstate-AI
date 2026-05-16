from rich.console import Console
from rich.prompt import Prompt

import time

from app.memory.chat_memory import ChatMemory
from app.memory.user_profile import UserProfile


from app.retrieval.query_normalizer import QueryNormalizer

from app.embeddings.embedder import Embedder
from app.embeddings.vector_store import VectorStore

from app.chunking.chunk import Chunk

from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.hybrid_retriever import HybridRetriever

from app.reranker.reranker import Reranker

from app.llm.ollama_client import OllamaClient

from app.retrieval.query_rewriter import QueryRewriter

from app.config.settings import (
    TOP_K_SEMANTIC,
    TOP_K_BM25,
    TOP_K_RERANK,
    ENABLE_RERANKING,
    SHOW_DEBUG_TIMINGS,
    MAX_CONTEXT_CHARS
)

console = Console()


def retrieve_context(
    query,
    embedder,
    vector_store,
    reranker
):

    start_time = time.time()

    # =========================
    # QUERY EMBEDDING
    # =========================

    query_embedding = embedder.embed_query(
        query
    )

    if SHOW_DEBUG_TIMINGS:

        console.print(
            f"[cyan]Query Embedding:[/cyan] "
            f"{time.time() - start_time:.2f}s"
        )

    # =========================
    # SEMANTIC SEARCH
    # =========================

    semantic_results = vector_store.search(
        query_embedding,
        top_k=TOP_K_SEMANTIC
    )

    if SHOW_DEBUG_TIMINGS:

        console.print(
            f"[cyan]Semantic Retrieval:[/cyan] "
            f"{time.time() - start_time:.2f}s"
        )

    # =========================
    # CONVERT TO CHUNKS
    # =========================

    chunks = []

    for doc, metadata in zip(
        semantic_results["documents"][0],
        semantic_results["metadatas"][0]
    ):

        chunks.append(

            Chunk(
                text=doc,
                metadata=metadata
            )
        )

    # =========================
    # BM25
    # =========================

    bm25 = BM25Retriever()

    bm25.build_index(
        chunks
    )

    bm25_results = bm25.search(
        query,
        top_k=TOP_K_BM25
    )

    if SHOW_DEBUG_TIMINGS:

        console.print(
            f"[cyan]BM25:[/cyan] "
            f"{time.time() - start_time:.2f}s"
        )

    # =========================
    # HYBRID MERGE
    # =========================

    hybrid_results = HybridRetriever.merge_results(
        semantic_results,
        bm25_results
    )

    # =========================
    # RERANKING
    # =========================

    if ENABLE_RERANKING:

        final_results = reranker.rerank(
            query,
            hybrid_results,
            top_k=TOP_K_RERANK
        )

    else:

        final_results = hybrid_results[
            :TOP_K_RERANK
        ]

    if SHOW_DEBUG_TIMINGS:

        console.print(
            f"[cyan]Reranking:[/cyan] "
            f"{time.time() - start_time:.2f}s"
        )

    # =========================
    # CONTEXT BUILD
    # =========================

    contexts = []

    sources = []

    for result in final_results:

        contexts.append(
            result["text"]
        )

        metadata = result["metadata"]

        source = {

            "file_name": metadata.get(
                "file_name",
                "Unknown"
            ),

            "page": metadata.get(
                "page",
                "N/A"
            )
        }

        if source not in sources:

            sources.append(source)

    context = "\n\n".join(
        contexts
    )

    context = context[
        :MAX_CONTEXT_CHARS
    ]

    if SHOW_DEBUG_TIMINGS:

        console.print(
            f"[bold magenta]Total Retrieval:[/bold magenta] "
            f"{time.time() - start_time:.2f}s\n"
        )

    return context, sources


def main():

    console.print(
        "\n[bold green]CYBERSEC RAG ASSISTANT[/bold green]\n"
    )

    console.print(
        "[bold yellow]Loading models...[/bold yellow]\n"
    )

    model_load_start = time.time()

    # =========================
    # LOAD MODELS
    # =========================

    embedder = Embedder()

    reranker = Reranker()

    vector_store = VectorStore()

    # =========================
    # MEMORY SYSTEM
    # =========================

    memory = ChatMemory()

    profile = UserProfile.load()

    console.print(
        f"[bold green]System Ready "
        f"({time.time() - model_load_start:.2f}s)[/bold green]\n"
    )

    while True:

        query = Prompt.ask(
            "\n[bold cyan]You[/bold cyan]"
        )

        # =========================
        # EMPTY QUERY PROTECTION
        # =========================

        query = query.strip()

        if not query:

            console.print(
                "\n[bold red]Please enter a question.[/bold red]"
            )

            continue

        if query.lower() in [

            "exit",
            "quit"
        ]:

            console.print(
                "\n[bold red]Goodbye[/bold red]\n"
            )

            break


        # =========================
        # UPDATE USER PROFILE
        # =========================

        profile = UserProfile.update_from_query(
            query
        )

        # =========================
        # QUERY REWRITE
        # =========================

        query = QueryRewriter.rewrite(
            query
        )

        # =========================
        # QUERY NORMALIZATION
        # =========================

        query = QueryNormalizer.normalize(
            query
        )

        # =========================
        # RETRIEVAL
        # =========================

        context, sources = retrieve_context(

            query,

            embedder,

            vector_store,

            reranker
        )

        # =========================
        # MEMORY CONTEXT
        # =========================

        chat_history = memory.get_context()

        console.print(
            "\n[bold yellow]Generating answer...[/bold yellow]\n"
        )

        console.print(
            f"[blue]Context Length:[/blue] "
            f"{len(context)} chars"
        )

        # =========================
        # LOW CONTEXT PROTECTION
        # =========================

        if len(context) < 250:

            console.print(
                "\n[bold red]Not enough relevant context found.[/bold red]\n"
            )

            continue

        generation_start = time.time()

        # =========================
        # GENERATION
        # =========================

        console.print(
            "\n[bold green]Assistant[/bold green]\n"
        )

        answer = OllamaClient.generate(

            query=query,

            context=context,

            memory=chat_history,

            profile=profile
        )


        generation_time = (
            time.time() - generation_start
        )

        console.print(
            f"\n[bold magenta]Generation Time:[/bold magenta] "
            f"{generation_time:.2f}s\n"
        )

        # =========================
        # SAVE MEMORY
        # =========================

        memory.add_user_message(
            query
        )

        memory.add_assistant_message(
            answer
        )

        # =========================
        # SOURCES
        # =========================

        console.print(
            "[bold cyan]Sources:[/bold cyan]"
        )

        for idx, source in enumerate(
            sources,
            start=1
        ):

            console.print(

                f"[green][{idx}][/green] "

                f"{source['file_name']} "

                f"(PDF Page: {source['page']})"
            )


if __name__ == "__main__":

    try:

        main()

    except KeyboardInterrupt:

        console.print(
            "\n\n[bold yellow]Shutdown Requested[/bold yellow]"
        )

        console.print(
            "[bold red]CyberSec RAG Assistant Closed[/bold red]\n"
        )

    except Exception as e:

        console.print(
            f"\n[bold red]Fatal Error:[/bold red] {e}\n"
        )