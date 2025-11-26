/**
 * Utility function to get book cover image URL from Open Library API
 */

/**
 * Get book cover URL from Open Library using ISBN
 * @param isbn - Book ISBN (10 or 13 digits)
 * @param size - Cover size: 'S' (small), 'M' (medium), 'L' (large)
 * @returns URL to the book cover image, or null if no ISBN
 */
export const getBookCoverUrl = (
    isbn?: string | null,
    size: "S" | "M" | "L" = "M"
): string | null => {
    if (!isbn) return null;

    // Clean ISBN (remove hyphens and spaces)
    const cleanIsbn = isbn.replace(/[-\s]/g, "");

    // Open Library Covers API
    // Docs: https://openlibrary.org/dev/docs/api/covers
    return `https://covers.openlibrary.org/b/isbn/${cleanIsbn}-${size}.jpg`;
};

/**
 * Get a placeholder book cover with the book title
 * @param title - Book title
 * @returns Data URL for SVG placeholder
 */
export const getPlaceholderCover = (title: string): string => {
    // Get first letter of title
    const letter = title.charAt(0).toUpperCase();

    // Generate a color based on the title
    const colors = [
        "#667eea",
        "#764ba2",
        "#f093fb",
        "#4facfe",
        "#43e97b",
        "#fa709a",
        "#fee140",
        "#30cfd0",
        "#a8edea",
        "#fed6e3",
        "#c471f5",
        "#fa71cd",
    ];

    const colorIndex = title.charCodeAt(0) % colors.length;
    const color = colors[colorIndex];

    // Create SVG
    const svg = `
        <svg width="200" height="300" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" style="stop-color:${color};stop-opacity:1" />
                    <stop offset="100%" style="stop-color:${color};stop-opacity:0.7" />
                </linearGradient>
            </defs>
            <rect width="200" height="300" fill="url(#grad)"/>
            <text x="50%" y="50%" font-family="Arial, sans-serif" font-size="80" 
                  fill="white" text-anchor="middle" dominant-baseline="middle">
                ${letter}
            </text>
        </svg>
    `.trim();

    return `data:image/svg+xml;base64,${btoa(svg)}`;
};
