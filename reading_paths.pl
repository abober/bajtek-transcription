% Local archive rules. Only ground catalog data crosses the JSON boundary.
:- use_module(library(http/json)).
:- dynamic article/4, part/3, glossary/3.
:- initialization(main, main).

load_article([A,Issue,Pages,Maps]) :- assertz(article(A,Issue,Pages,Maps)).
load_part([Run,N,A]) :- assertz(part(Run,N,A)).
load_glossary([Source,Game,Page]) :- assertz(glossary(Source,Game,Page)).

% Never skip an absent intermediate part or infer succession from a tag.
adjacent(A,B) :-
    part(Run,N,A), M is N+1, part(Run,M,B),
    article(A,I,_,_), article(B,J,_,_), I @< J.

forward(A,[A]).
forward(A,[A|Rest]) :- adjacent(A,B), forward(B,Rest).

path(A,Count,Path) :-
    forward(A,Path), length(Path,L), Count is L-1.
path(A,Count,Path) :-
    part(Run,_,A), part(Run,_,B), A \== B,
    forward(B,Back), last(Back,A), reverse(Back,Path),
    length(Path,L), Count is 1-L.

% A route returns the exact sequence and the pages in original reading order.
route(A,_{steps:Count, via:Path, pages:Pages}) :-
    path(A,Count,Path), last(Path,Target), article(Target,_,Pages,_).

related(A,_{kind:glossary, article:B, pages:[P]}) :-
    glossary(B,A,P), article(A,I,_,Maps), Maps \= [],
    article(B,I,Ps,_), memberchk(P,Ps).
related(A,_{kind:map, article:B, pages:Maps}) :-
    glossary(A,B,P), article(A,I,Ps,_), memberchk(P,Ps),
    article(B,I,_,Maps), Maps \= [].

entry(A,_{id:A,part:N,run:Run,routes:Routes,related:Related,maps:Maps,turns:Turns}) :-
    article(A,_,Pages,Maps),
    (part(Run,N,A) -> true ; N=0, Run=none),
    findall(R,route(A,R),Routes),
    findall(X,related(A,X),Related),
    findall([P,Q],nextto(P,Q,Pages),Turns).

main :-
    json_read_dict(current_input,D,[value_string_as(atom)]),
    maplist(load_article,D.articles), maplist(load_part,D.parts),
    maplist(load_glossary,D.glossaries),
    findall(E,entry(_,E),Entries),
    json_write_dict(current_output,Entries,[width(0)]), nl.
