import './searchBar.css';

interface SearchBarProps {
    valor: string;
    onChange: (valor: string) => void;
    placeholder?: string;
}

function SearchBar({
    valor,
    onChange,
    placeholder = 'Pesquisar...'
}: SearchBarProps) {
    return (
        <div className="search-container">

            <span className="search-icon">⌕</span>

            <input
                type="search"
                value={valor}
                onChange={(e) => onChange(e.target.value)}
                placeholder={placeholder}
                className="search-input"
            />

        </div>
    );
}

export default SearchBar;