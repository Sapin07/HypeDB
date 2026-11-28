import { Search } from 'lucide-react';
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

            <Search className="search-icon" size={16} aria-hidden />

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