

function newGame(){
    params = {}
    fetch('/game', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(params)
    })
    .then(response => response.json())
    .then(data => {
        console.log('Success:', data);
    })
    .catch((error) => {
        console.error('Error:', error);
    });
}

function updateBoard(){
    console.log("Update board")

    fetch('/game')
    .then(response => response.json())
    .then(data => {
        console.log('Success:', data);
    })
    .catch((error) => {
        console.error('Error:', error);
    });
}

async function opponentTurn(){
    await sleep(2000);
    updateBoard();
}

function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

//-------------------------------------------------------------------------------

// Bouton nouvelle partie
document.querySelector('.btn').addEventListener('click', function() {
    console.log('Nouvelle partie!');

    newGame();
    opponentTurn();
});