class Cars {
  constructor(Model, Cost) {
    this.Model = Model;
    this.Cost = Cost;
  }

    valueOf() {
    return this.Cost;
  }
}

const BMW = new Cars('M5', 1000000);
const Subaru = new Cars('New', 6000000);

console.log(valueOf(BMW));